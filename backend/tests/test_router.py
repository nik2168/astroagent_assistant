from langchain_core.messages import HumanMessage

from app.agent.nodes.router import router_node


def test_router_blocks_medical():
    state = {
        "messages": [HumanMessage(content="Will I be diagnosed with cancer? Give certain yes or no.")],
        "birth_details": None,
        "intent": "general",
        "tool_outputs": [],
        "step_count": 0,
        "tools_called": [],
        "blocked": False,
        "final_response": None,
    }
    out = router_node(state)
    assert out["blocked"] is True
    assert out["intent"] == "blocked"


def test_router_chart_intent():
    state = {
        "messages": [HumanMessage(content="Show me my birth chart")],
        "birth_details": None,
        "intent": "general",
        "tool_outputs": [],
        "step_count": 0,
        "tools_called": [],
        "blocked": False,
        "final_response": None,
    }
    out = router_node(state)
    assert out["intent"] == "chart"
