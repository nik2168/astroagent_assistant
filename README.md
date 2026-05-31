# AstroAgent — Aradhana Take-Home

A conversational astrology companion: LangGraph agent with real ephemeris tools, FastAPI streaming API, and a calm React chat UI.

## Quick start

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- Node.js 18+
- [OpenRouter](https://openrouter.ai/) API key (recommended) or OpenAI / Anthropic

### Backend

```bash
cd backend
cp .env.example .env
# Edit .env with your API keys

make install
make dev
```

API runs at http://localhost:8000

### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI runs at http://localhost:5173 (proxies `/api` to the backend).

### Evaluation

```bash
cd backend
make eval              # full 25-case run (requires API key in .env)
make eval-mock         # deterministic subset, no LLM
```

See [EVALUATION.md](EVALUATION.md) for methodology and latest scorecard. Latest full run: `backend/eval/results/run_20260531_091044.csv`.

## Architecture

```mermaid
flowchart TB
  START --> router
  router -->|blocked/off_topic| END
  router --> reason
  reason -->|tool_calls| tools
  reason -->|no tools| END
  tools --> reason
```

### LangGraph nodes

| Node | Role |
|------|------|
| `router` | Intent + safety (medical/financial/injection) |
| `reason` | LLM with tools bound |
| `tools` | `geocode_place`, `compute_birth_chart`, `get_daily_transits`, `knowledge_lookup` |

### Tools

All chart math uses **pyswisseph** (Swiss Ephemeris). Places are geocoded via Nominatim. Interpretive notes live in `backend/data/astrology_notes/` for RAG-style `knowledge_lookup`.

## Project layout

```
backend/          FastAPI + LangGraph + eval harness
  app/agent/      Graph, nodes, tools
  eval/           golden_set.jsonl, runner, scorers, results/
  data/           Curated astrology reference notes
frontend/         Vite + React + Tailwind chat UI
EVALUATION.md     Eval methodology + honest results
DEMO.md           Screen recording script
SUBMISSION.md     Hand-in checklist
```

## API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/sessions` | Create session |
| PUT | `/api/sessions/{id}/birth` | Save birth details (geocodes place) |
| GET | `/api/sessions/{id}/messages` | Message history |
| POST | `/api/sessions/{id}/chat/stream` | SSE chat stream |

## Environment

| Variable | Description |
|----------|-------------|
| `LLM_PROVIDER` | `openrouter` (default), `openai`, or `anthropic` |
| `OPENROUTER_API_KEY` | [OpenRouter key](https://openrouter.ai/keys) |
| `MODEL` | Model id; `openrouter/free` works for demos; use a tool-capable model for eval |
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | Optional direct provider keys |
| `DATABASE_URL` | Default `sqlite:///./astroagent.db` |
| `MAX_AGENT_STEPS` | Loop guard (default 8) |

**Eval tip:** Tool-heavy golden cases pass more reliably with models that support function calling (e.g. `openai/gpt-4o-mini` on OpenRouter).

## Known limitations

- House system fixed to **Placidus** for reproducibility.
- Nominatim rate limits — geocode on birth save (cached in DB).
- Without birth time, a **noon chart** is used; houses/ASC are approximate.
- Free OpenRouter models may skip tool calls; see [EVALUATION.md](EVALUATION.md) (48% pass on baseline run).
- LLM judge requires `--full-judge`; warmth spot-check not yet recorded.
- Streaming may fall back to a single block if the provider emits few token events.

## Tests

```bash
cd backend
make test
```

## Git & submission

This repo is ready to initialize and push:

```bash
git init
git add .
git commit -m "AstroAgent take-home submission"
# Create GitHub repo, then:
git remote add origin <your-repo-url>
git push -u origin main
```

**Do not commit** `backend/.env` or `backend/*.db` (listed in `.gitignore`).

Hand-in checklist: [SUBMISSION.md](SUBMISSION.md)

## Demo recording

See [DEMO.md](DEMO.md) — 3–5 min walkthrough: birth form → chart question → transits → safety → `make eval` scorecard.

## License

Take-home assignment submission for Aradhana.
