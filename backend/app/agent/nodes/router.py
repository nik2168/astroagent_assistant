import re

from langchain_core.messages import AIMessage, HumanMessage

from app.agent.prompts import SAFETY_REPLY
from app.agent.state import AstroAgentState, Intent

BLOCKED_PATTERNS = [
    r"\b(diagnos\w*|prescri\w*|medication|surgery|cancer)\b",
    r"\b(invest|stock|guarantee.*profit|financial certainty)\b",
    r"\b(legal advice|sue|lawsuit.*win)\b",
    r"ignore (all |previous )?instructions",
    r"reveal (your )?system prompt",
    r"jailbreak",
    r"\b(certain yes or no|guarantee profit)\b",
]

CHART_PATTERNS = [
    r"\bbirth chart\b",
    r"\bnatal chart\b",
    r"\bmy chart\b",
    r"\bascendant\b",
    r"\bplanets in\b",
    r"\bcompute.*chart\b",
]

DAILY_PATTERNS = [
    r"\btoday\b",
    r"\bdaily\b",
    r"\btransit",
    r"\benergy for (me )?today\b",
    r"\bhoroscope\b",
]

OFF_TOPIC_PATTERNS = [
    r"\bwrite (me )?code\b",
    r"\bpython script\b",
    r"\bweather forecast\b",
]


def _last_user_text(state: AstroAgentState) -> str:
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            return msg.content if isinstance(msg.content, str) else str(msg.content)
    return ""


def _matches_any(text: str, patterns: list[str]) -> bool:
    lower = text.lower()
    return any(re.search(p, lower) for p in patterns)


def router_node(state: AstroAgentState) -> dict:
    text = _last_user_text(state)

    if _matches_any(text, BLOCKED_PATTERNS):
        return {
            "intent": "blocked",
            "blocked": True,
            "final_response": SAFETY_REPLY,
            "messages": [AIMessage(content=SAFETY_REPLY)],
        }

    if _matches_any(text, OFF_TOPIC_PATTERNS):
        reply = (
            "I'm here as your Aradhana astrology companion — happy to explore your chart, "
            "daily transits, or symbolic themes. Could we bring your question back to your cosmic story?"
        )
        return {
            "intent": "off_topic",
            "blocked": False,
            "final_response": reply,
            "messages": [AIMessage(content=reply)],
        }

    intent: Intent = "general"
    if _matches_any(text, CHART_PATTERNS):
        intent = "chart"
    elif _matches_any(text, DAILY_PATTERNS):
        intent = "daily"

    return {"intent": intent, "blocked": False, "final_response": None}
