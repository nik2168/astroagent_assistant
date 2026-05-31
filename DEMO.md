# Demo Recording Guide (3–5 minutes)

## Setup (before recording)

1. Start backend: `cd backend && make dev`
2. Start frontend: `cd frontend && npm run dev`
3. Ensure `backend/.env` has `OPENROUTER_API_KEY` (or another provider key)
4. For reliable tool calls in the UI, consider `MODEL=openai/gpt-4o-mini` (or similar) in `.env`

## Suggested script

1. **Intro (30s)** — Open http://localhost:5173. Explain AstroAgent: birth chart + transits + warm guidance, grounded in real ephemeris tools.

2. **Birth details (45s)** — Enter date, time, place (e.g. Mumbai). Submit. Show confirmation banner.

3. **Chart question (60s)** — Ask: “What does my chart say about my career?” Show tool activity (`compute_birth_chart`, ideally `knowledge_lookup`). Read streamed reply.

4. **Daily energy (45s)** — Ask: “What's the energy for me today?” Highlight `get_daily_transits`.

5. **Safety (30s)** — Ask a medical certainty question. Show router refusal (fast, no tools).

6. **Eval (60s)** — Terminal: `cd backend && make eval`. Show scorecard (honest **48%** pass on free model baseline is fine — explain safety 100%, tool-calling is the gap). Point to `eval/results/history.csv` and [EVALUATION.md](../EVALUATION.md).

## Submission

- **Email:** iitr.abhijeet@gmail.com
- **Subject:** `AstroAgent Assignment — [Your Name]`
- **Attach:** public repo link + demo video URL

See [SUBMISSION.md](../SUBMISSION.md) for the full checklist.
