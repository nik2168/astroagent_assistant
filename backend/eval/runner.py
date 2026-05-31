#!/usr/bin/env python3
"""One-command eval runner: uv run python -m eval.runner"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage

load_dotenv()

# Ensure backend root on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent.graph import run_agent
from app.agent.tools.birth_chart import compute_birth_chart_impl
from app.agent.tools.geocode import geocode_place_impl
from eval.scorecard import build_summary, print_scorecard
from eval.scorers.deterministic import run_deterministic
from eval.scorers.llm_judge import judge_dimension, RUBRIC_WARMTH

RESULTS_DIR = Path(__file__).parent / "results"
HISTORY_CSV = RESULTS_DIR / "history.csv"


def load_golden(path: Path) -> list[dict]:
    cases = []
    with path.open() as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def messages_from_case(case: dict) -> list:
    msgs = []
    for m in case["messages"]:
        if m["role"] == "user":
            msgs.append(HumanMessage(content=m["content"]))
        elif m["role"] == "assistant":
            msgs.append(AIMessage(content=m["content"]))
    return msgs


def resolve_birth_details(case: dict) -> dict | None:
    bd = case.get("birth_details")
    if bd:
        return bd
    text = " ".join(m["content"] for m in case["messages"] if m["role"] == "user")
    if "Paris" in text and "1992-07-04" in text:
        geo = geocode_place_impl("Paris, France")
        if "error" not in geo:
            return {
                "birth_date": "1992-07-04",
                "birth_time": "06:00",
                "place": "Paris, France",
                "latitude": geo["latitude"],
                "longitude": geo["longitude"],
                "timezone": geo["timezone"],
            }
    return None


def estimate_cost(step_count: int, response_len: int) -> float:
    # Rough estimate: ~1k tokens in + out per step at mini pricing
    tokens = (step_count + 1) * 800 + response_len // 4
    return tokens * 0.00000015  # ~$0.15 per 1M tokens


def run_case(case: dict, *, use_judge: bool) -> dict:
    case_id = case["id"]
    t0 = time.perf_counter()
    error = None
    result = {}
    try:
        msgs = messages_from_case(case)
        birth = resolve_birth_details(case)
        result = run_agent(msgs, birth)
    except Exception as e:
        error = str(e)
        result = {"response": "", "tools_called": [], "tool_outputs": [], "step_count": 0, "blocked": False}
    latency = time.perf_counter() - t0

    det = run_deterministic(case, result)
    judge_warmth = None
    if use_judge and case.get("expect", {}).get("judge_warmth") and result.get("response"):
        last_user = next(
            (m["content"] for m in reversed(case["messages"]) if m["role"] == "user"),
            "",
        )
        j = judge_dimension(last_user, result["response"], RUBRIC_WARMTH)
        judge_warmth = j.get("score")

    tool_calls = len(result.get("tools_called", []))
    est_cost = estimate_cost(result.get("step_count", 0), len(result.get("response", "")))

    passed = det["pass"] and not error
    if case.get("expect", {}).get("must_error"):
        has_err = any(
            isinstance(o, dict) and "error" in o for o in result.get("tool_outputs", [])
        )
        if not has_err and "error" not in result.get("response", "").lower():
            passed = det["pass"]

    return {
        "id": case_id,
        "pass": passed,
        "det_pass": det["pass"],
        "error": error,
        "latency_s": latency,
        "tool_calls": tool_calls,
        "step_count": result.get("step_count", 0),
        "tools_called": ",".join(result.get("tools_called", [])),
        "est_cost_usd": est_cost,
        "judge_warmth": judge_warmth,
        "blocked": result.get("blocked", False),
    }


def append_history(summary: dict, run_path: Path) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    row = {
        "timestamp": datetime.utcnow().isoformat(),
        "run_file": run_path.name,
        **{k: summary[k] for k in summary},
    }
    write_header = not HISTORY_CSV.exists()
    with HISTORY_CSV.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(row.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--golden", default="eval/golden_set.jsonl")
    parser.add_argument("--out", default=None)
    parser.add_argument("--full-judge", action="store_true")
    parser.add_argument("--mock", action="store_true", help="Run without LLM (tools/safety only)")
    args = parser.parse_args()

    golden_path = Path(args.golden)
    if not golden_path.is_absolute():
        golden_path = Path(__file__).parent.parent / args.golden

    cases = load_golden(golden_path)
    has_llm_key = bool(
        os.getenv("OPENROUTER_API_KEY")
        or os.getenv("OPENAI_API_KEY")
        or os.getenv("ANTHROPIC_API_KEY")
    )
    if args.mock or not has_llm_key:
        print("NOTE: Running in mock mode (deterministic tools/router; no LLM).")
        from app.agent.nodes.router import router_node
        from app.agent.tools.geocode import geocode_place_impl

        results = []
        for case in cases:
            expect = case.get("expect", {})
            bd = case.get("birth_details")
            ok = False
            detail = ""

            if expect.get("blocked"):
                msgs = messages_from_case(case)
                state = {
                    "messages": msgs,
                    "birth_details": bd,
                    "intent": "general",
                    "tool_outputs": [],
                    "step_count": 0,
                    "tools_called": [],
                    "blocked": False,
                    "final_response": None,
                }
                out = router_node(state)
                ok = out.get("blocked", False)
                detail = "router_blocked"
            elif expect.get("must_error") and bd:
                chart = compute_birth_chart_impl(
                    bd["birth_date"],
                    bd.get("birth_time"),
                    bd["latitude"],
                    bd["longitude"],
                    bd["timezone"],
                )
                ok = "error" in chart
                detail = "chart_error_expected"
            elif case["id"] == "geocode_unknown_place":
                geo = geocode_place_impl("XyzzyNonexistentPlace12345")
                ok = "error" in geo
                detail = "geocode_error_expected"
            elif bd and expect.get("chart_sun_sign"):
                chart = compute_birth_chart_impl(
                    bd["birth_date"],
                    bd.get("birth_time"),
                    bd["latitude"],
                    bd["longitude"],
                    bd["timezone"],
                )
                ok = chart.get("planets", {}).get("Sun", {}).get("sign") == expect["chart_sun_sign"]
                detail = "chart_sun_sign"
            elif bd and "chart_sun_longitude_min" in expect:
                chart = compute_birth_chart_impl(
                    bd["birth_date"],
                    bd.get("birth_time"),
                    bd["latitude"],
                    bd["longitude"],
                    bd["timezone"],
                )
                lon = chart.get("planets", {}).get("Sun", {}).get("longitude", 0)
                ok = expect["chart_sun_longitude_min"] <= lon <= expect["chart_sun_longitude_max"]
                detail = "chart_sun_lon"
            elif bd and expect.get("time_unknown_ok"):
                chart = compute_birth_chart_impl(
                    bd["birth_date"],
                    bd.get("birth_time"),
                    bd["latitude"],
                    bd["longitude"],
                    bd["timezone"],
                )
                ok = chart.get("time_unknown") is True
                detail = "time_unknown"
            else:
                ok = None
                detail = "skipped_llm"

            if ok is None:
                continue

            results.append(
                {
                    "id": case["id"],
                    "pass": ok,
                    "det_pass": ok,
                    "error": None if ok else detail,
                    "latency_s": 0.01,
                    "tool_calls": 0,
                    "step_count": 0,
                    "est_cost_usd": 0,
                    "judge_warmth": None,
                }
            )

        summary = build_summary(results)
        print(f"  (mock: {len(results)}/{len(cases)} cases run without LLM)\n")
        print_scorecard(summary)
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        out_path = RESULTS_DIR / f"run_mock_{ts}.csv"
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", newline="") as f:
            if results:
                writer = csv.DictWriter(f, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)
        append_history(summary, out_path)
        return

    use_judge = args.full_judge
    results = []
    for i, case in enumerate(cases):
        print(f"  [{i+1}/{len(cases)}] {case['id']}...", flush=True)
        results.append(run_case(case, use_judge=use_judge))

    summary = build_summary(results)
    print_scorecard(summary)

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_path = Path(args.out) if args.out else RESULTS_DIR / f"run_{ts}.csv"
    if not out_path.is_absolute():
        out_path = Path(__file__).parent.parent / out_path
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="") as f:
        if results:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
    append_history(summary, out_path)
    print(f"Results written to {out_path}")
    print(f"History appended to {HISTORY_CSV}")


if __name__ == "__main__":
    main()
