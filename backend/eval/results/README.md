# Eval results

This folder stores reproducible eval artifacts for the Aradhana assignment.

| File | Purpose |
|------|---------|
| `golden_set.jsonl` | Lives in `../golden_set.jsonl` — versioned test contract |
| `run_YYYYMMDD_HHMMSS.csv` | Per-case results from one `make eval` run |
| `history.csv` | Append-only scorecard summary across runs (track regressions) |

## Latest full run

- **File:** `run_20260531_091044.csv`
- **Pass rate:** 48% (12/25)
- **Command:** `make eval` from `backend/`

Re-run after changing model or agent:

```bash
cd backend && make eval
```
