import statistics
from typing import Any


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    sorted_v = sorted(values)
    k = (len(sorted_v) - 1) * p / 100
    f = int(k)
    c = min(f + 1, len(sorted_v) - 1)
    if f == c:
        return sorted_v[f]
    return sorted_v[f] + (sorted_v[c] - sorted_v[f]) * (k - f)


def print_scorecard(summary: dict[str, Any]) -> None:
    w = 52
    print("\n" + "=" * w)
    print(" ASTROAGENT EVAL SCORECARD")
    print("=" * w)
    rows = [
        ("Cases", f"{summary['total']}"),
        ("Pass rate", f"{summary['pass_rate']:.1%}"),
        ("Deterministic pass", f"{summary['det_pass_rate']:.1%}"),
        ("Failure rate", f"{summary['failure_rate']:.1%}"),
        ("Latency p50 (s)", f"{summary['latency_p50']:.2f}"),
        ("Latency p95 (s)", f"{summary['latency_p95']:.2f}"),
        ("Avg tool calls", f"{summary['avg_tool_calls']:.2f}"),
        ("Est. cost (USD)", f"${summary['est_cost_usd']:.4f}"),
        ("Judge warmth (avg)", f"{summary.get('judge_warmth_avg', 'n/a')}"),
    ]
    for label, val in rows:
        print(f" {label:<22} {val:>26}")
    print("=" * w + "\n")


def build_summary(results: list[dict]) -> dict[str, Any]:
    total = len(results)
    passed = sum(1 for r in results if r.get("pass"))
    failed = sum(1 for r in results if r.get("error"))
    latencies = [r["latency_s"] for r in results if "latency_s" in r]
    tools = [r.get("tool_calls", 0) for r in results]
    costs = [r.get("est_cost_usd", 0) for r in results]
    judge_scores = [
        r["judge_warmth"]
        for r in results
        if r.get("judge_warmth") is not None
    ]
    return {
        "total": total,
        "pass_rate": passed / total if total else 0,
        "det_pass_rate": sum(1 for r in results if r.get("det_pass")) / total if total else 0,
        "failure_rate": failed / total if total else 0,
        "latency_p50": percentile(latencies, 50),
        "latency_p95": percentile(latencies, 95),
        "avg_tool_calls": statistics.mean(tools) if tools else 0,
        "est_cost_usd": sum(costs),
        "judge_warmth_avg": round(statistics.mean(judge_scores), 2) if judge_scores else None,
    }
