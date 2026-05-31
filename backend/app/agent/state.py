from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


Intent = Literal["chart", "daily", "general", "off_topic", "blocked"]


class BirthDetailsDict(TypedDict, total=False):
    birth_date: str
    birth_time: str | None
    place: str
    latitude: float
    longitude: float
    timezone: str


class AstroAgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    birth_details: BirthDetailsDict | None
    intent: Intent
    tool_outputs: list[dict[str, Any]]
    step_count: int
    tools_called: list[str]
    blocked: bool
    final_response: str | None
