from langchain_core.messages import AIMessage, SystemMessage, ToolMessage

from app.agent.prompts import SYSTEM_PROMPT
from app.agent.state import AstroAgentState
from app.agent.tools import ALL_TOOLS
from app.config import get_settings
from app.llm.factory import get_chat_model


def _birth_context(state: AstroAgentState) -> str:
    bd = state.get("birth_details")
    if not bd:
        return "Birth details: not yet provided."
    parts = [
        f"Date: {bd.get('birth_date')}",
        f"Time: {bd.get('birth_time') or 'unknown (use noon chart)'}",
        f"Place: {bd.get('place')}",
        f"Lat/Lon: {bd.get('latitude')}, {bd.get('longitude')}",
        f"Timezone: {bd.get('timezone')}",
    ]
    return "Birth details:\n" + "\n".join(parts)


def reason_node(state: AstroAgentState) -> dict:
    settings = get_settings()
    if state.get("blocked") and state.get("final_response"):
        return {}

    intent = state.get("intent", "general")
    intent_hint = f"Detected intent: {intent}. Use tools when factual data is needed."

    llm = get_chat_model(temperature=0.7)
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    system = SystemMessage(
        content=f"{SYSTEM_PROMPT}\n\n{_birth_context(state)}\n\n{intent_hint}"
    )
    messages = [system] + list(state["messages"])
    response = llm_with_tools.invoke(messages)

    step = state.get("step_count", 0) + 1
    return {"messages": [response], "step_count": step}


def extract_tool_calls_from_messages(state: AstroAgentState) -> list[str]:
    names = []
    for msg in reversed(state["messages"]):
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tc in msg.tool_calls:
                names.append(tc["name"])
            break
    return names
