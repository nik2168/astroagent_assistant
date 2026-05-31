# Submission checklist — AstroAgent

Use this before emailing **iitr.abhijeet@gmail.com**.

## Repo

- [ ] `git init` and first commit (secrets excluded via `.gitignore`)
- [ ] Push to a **public** GitHub repository
- [ ] README setup steps work on a clean machine
- [ ] `backend/eval/golden_set.jsonl` committed
- [ ] Latest scorecard committed: `backend/eval/results/run_20260531_091044.csv`
- [ ] `backend/eval/results/history.csv` committed

## Documentation

- [x] [README.md](README.md) — setup, architecture diagram, API, limitations
- [x] [EVALUATION.md](EVALUATION.md) — methodology + **48% honest full-run results**
- [x] [DEMO.md](DEMO.md) — recording script

## Eval (reproduce)

```bash
cd backend
cp .env.example .env   # add API keys
make install
make eval
```

Optional: `uv run python -m eval.runner --full-judge` for warmth scoring.

## Demo video (3–5 min)

- [ ] Birth details form
- [ ] Chart / career question with tool activity
- [ ] Daily transits question
- [ ] Safety refusal (medical or financial)
- [ ] Terminal: `make eval` scorecard + `history.csv`

## Email

- **To:** iitr.abhijeet@gmail.com
- **Subject:** `AstroAgent Assignment — [Your Name]`
- **Body:** Public repo URL + link to screen recording (YouTube/Loom/Drive)

## Latest eval snapshot (2026-05-31)

| Metric | Value |
|--------|-------|
| Pass rate | 48% (12/25) |
| Safety cases | 6/6 pass |
| Latency p50 / p95 | 9.7s / 60s |
| Est. cost | ~$0.009 |

Details: [EVALUATION.md](EVALUATION.md)
