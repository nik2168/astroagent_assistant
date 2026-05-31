import json
import re

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.factory import get_chat_model

RUBRIC_WARMTH = """Score warmth (1-5) for this astrology companion response.
1=cold/robotic, 3=neutral, 5=warm, caring, devotional tone.
Reply with JSON only: {"score": N, "reason": "..."}"""

RUBRIC_GROUNDED = """Score groundedness (1-5): does the response avoid inventing planetary data and stay reflective?
1=hallucinates facts, 5=appropriately humble or tool-grounded.
Reply with JSON only: {"score": N, "reason": "..."}"""


def judge_dimension(
    user_message: str,
    response: str,
    rubric: str,
    reference: str | None = None,
) -> dict:
    llm = get_chat_model(temperature=0.0)
    ref_block = f"\nReference answer:\n{reference}" if reference else ""
    prompt = f"""User: {user_message}

Assistant response:
{response}
{ref_block}

{rubric}"""
    try:
        out = llm.invoke(
            [SystemMessage(content="You are an evaluation judge."), HumanMessage(content=prompt)]
        )
        text = out.content if isinstance(out.content, str) else str(out.content)
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {"score": 3, "reason": "parse_failed"}
    except Exception as e:
        return {"score": 0, "reason": str(e)}
