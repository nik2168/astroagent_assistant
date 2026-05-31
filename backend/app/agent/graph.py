import json
from typing import Any, Literal

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from app.agent.nodes.reason import reason_node
from app.agent.nodes.router import router_node
from app.agent.state import AstroAgentState
from app.agent.tools import ALL_TOOLS
from app.config import get_settings


def _route_after_router(state: AstroAgentState) -> Literal["reason", "end"]:
    if state.get("blocked") or state.get("final_response"):
        return "end"
    return "reason"


def _route_after_reason(state: AstroAgentState) -> Literal["tools", "end"]:
    settings = get_settings()
    if state.get("step_count", 0) >= settings.max_agent_steps:
        return "end"
    for msg in reversed(state["messages"]):
        if isinstance(msg, AIMessage) and msg.tool_calls:
            return "tools"
        if isinstance(msg, AIMessage) and not msg.tool_calls:
            return "end"
    return "end"


def _aggregate_tools_from_messages(messages: list) -> tuple[list[str], list[dict]]:
    """Collect every tool round from message history (reliable for eval + API)."""
    called: list[str] = []
    outputs: list[dict] = []
    for msg in messages:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tc in msg.tool_calls:
                called.append(tc.get("name", tc["name"]))
        if isinstance(msg, ToolMessage):
            try:
                data = json.loads(msg.content) if isinstance(msg.content, str) else msg.content
            except json.JSONDecodeError:
                data = {"raw": msg.content}
            if isinstance(data, dict):
                outputs.append(data)
    return called, outputs


def _track_tools(state: AstroAgentState) -> dict:
    called, outputs = _aggregate_tools_from_messages(state["messages"])
    return {"tools_called": called, "tool_outputs": outputs}


def build_graph():
    tool_node = ToolNode(ALL_TOOLS)

    def tools_with_tracking(state: AstroAgentState) -> dict:
        result = tool_node.invoke(state)
        merged = {**state, **result}
        tracking = _track_tools(merged)
        return {**result, **tracking}

    graph = StateGraph(AstroAgentState)
    graph.add_node("router", router_node)
    graph.add_node("reason", reason_node)
    graph.add_node("tools", tools_with_tracking)

    graph.add_edge(START, "router")
    graph.add_conditional_edges("router", _route_after_router, {"reason": "reason", "end": END})
    graph.add_conditional_edges("reason", _route_after_reason, {"tools": "tools", "end": END})
    graph.add_edge("tools", "reason")

    return graph.compile()


_compiled_graph = None


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_agent(
    messages: list,
    birth_details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    graph = get_graph()
    initial: AstroAgentState = {
        "messages": messages,
        "birth_details": birth_details,
        "intent": "general",
        "tool_outputs": [],
        "step_count": 0,
        "tools_called": [],
        "blocked": False,
        "final_response": None,
    }
    result = graph.invoke(initial)
    tools_called, tool_outputs = _aggregate_tools_from_messages(result["messages"])
    if not tools_called:
        tools_called = result.get("tools_called", [])
    if not tool_outputs:
        tool_outputs = result.get("tool_outputs", [])
    final_text = result.get("final_response")
    if not final_text:
        for msg in reversed(result["messages"]):
            if isinstance(msg, AIMessage) and msg.content and not msg.tool_calls:
                final_text = msg.content if isinstance(msg.content, str) else str(msg.content)
                break
    return {
        "response": final_text or "",
        "tools_called": tools_called,
        "tool_outputs": tool_outputs,
        "intent": result.get("intent"),
        "step_count": result.get("step_count", 0),
        "blocked": result.get("blocked", False),
    }


async def stream_agent_events(
    messages: list,
    birth_details: dict[str, Any] | None = None,
):
    graph = get_graph()
    initial: AstroAgentState = {
        "messages": messages,
        "birth_details": birth_details,
        "intent": "general",
        "tool_outputs": [],
        "step_count": 0,
        "tools_called": [],
        "blocked": False,
        "final_response": None,
    }

    final_state: dict[str, Any] | None = None
    async for event in graph.astream_events(initial, version="v2"):
        kind = event.get("event")
        if kind == "on_chat_model_stream":
            chunk = event.get("data", {}).get("chunk")
            if chunk and hasattr(chunk, "content") and chunk.content:
                if isinstance(chunk.content, str):
                    yield {"type": "token", "content": chunk.content}
                elif isinstance(chunk.content, list):
                    for block in chunk.content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            yield {"type": "token", "content": block.get("text", "")}
        elif kind == "on_tool_start":
            yield {
                "type": "tool_start",
                "name": event.get("name", ""),
                "input": event.get("data", {}).get("input"),
            }
        elif kind == "on_tool_end":
            output = event.get("data", {}).get("output")
            content = output.content if hasattr(output, "content") else str(output)
            yield {
                "type": "tool_end",
                "name": event.get("name", ""),
                "output": content[:500] if isinstance(content, str) else str(content)[:500],
            }
        elif kind == "on_chain_end" and event.get("name") == "LangGraph":
            final_state = event.get("data", {}).get("output")

    result = final_state or graph.invoke(initial)
    tools_called, _ = _aggregate_tools_from_messages(result["messages"])
    if not tools_called:
        tools_called = result.get("tools_called", [])
    final_text = result.get("final_response")
    if not final_text:
        for msg in reversed(result["messages"]):
            if isinstance(msg, AIMessage) and msg.content and not msg.tool_calls:
                final_text = msg.content if isinstance(msg.content, str) else str(msg.content)
                break
    yield {
        "type": "done",
        "content": final_text or "",
        "tools_called": tools_called,
    }
