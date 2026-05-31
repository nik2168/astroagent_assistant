import json
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from app.agent.graph import run_agent, stream_agent_events
from app.db.repository import SessionRepository

router = APIRouter(tags=["chat"])
repo = SessionRepository()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)


def _birth_dict(session_id: str) -> dict | None:
    bd = repo.get_birth_details(session_id)
    if not bd:
        return None
    return {
        "birth_date": bd.birth_date,
        "birth_time": bd.birth_time,
        "place": bd.place,
        "latitude": bd.latitude,
        "longitude": bd.longitude,
        "timezone": bd.timezone,
    }


def _history_messages(session_id: str) -> list:
    msgs = repo.get_messages(session_id)
    lc = []
    for m in msgs:
        if m.role == "user":
            lc.append(HumanMessage(content=m.content))
        elif m.role == "assistant":
            lc.append(AIMessage(content=m.content))
    return lc


@router.post("/sessions/{session_id}/chat")
def chat_sync(session_id: str, body: ChatRequest):
    if not repo.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    history = _history_messages(session_id)
    history.append(HumanMessage(content=body.message))
    repo.add_message(session_id, "user", body.message)

    result = run_agent(history, _birth_dict(session_id))
    repo.add_message(
        session_id,
        "assistant",
        result["response"],
        tool_metadata={"tools_called": result.get("tools_called", [])},
    )
    return result


@router.post("/sessions/{session_id}/chat/stream")
async def chat_stream(session_id: str, body: ChatRequest):
    if not repo.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    history = _history_messages(session_id)
    history.append(HumanMessage(content=body.message))
    repo.add_message(session_id, "user", body.message)
    birth = _birth_dict(session_id)

    async def event_generator() -> AsyncGenerator[dict, None]:
        collected_tokens: list[str] = []
        tools_called: list[str] = []
        try:
            async for event in stream_agent_events(history, birth):
                if event["type"] == "token":
                    collected_tokens.append(event.get("content", ""))
                elif event["type"] == "done":
                    tools_called = event.get("tools_called", [])
                    if not collected_tokens and event.get("content"):
                        collected_tokens.append(event["content"])
                yield {"event": event["type"], "data": json.dumps(event)}
        except Exception as e:
            yield {"event": "error", "data": json.dumps({"type": "error", "message": str(e)})}
            return

        final = "".join(collected_tokens)
        if not final:
            result = run_agent(history, birth)
            final = result["response"]
            tools_called = result.get("tools_called", [])

        repo.add_message(
            session_id,
            "assistant",
            final,
            tool_metadata={"tools_called": tools_called},
        )
        yield {"event": "done", "data": json.dumps({"type": "done", "content": final})}

    return EventSourceResponse(event_generator())
