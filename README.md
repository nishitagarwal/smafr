# Leverage Log

> Creativity is god

A tiny single-file app: log thoughts throughout the day, then have Claude
reflect on **how you built leverage** that day.

- FastAPI backend, single HTML page
- Thoughts persist as plain markdown files in `thoughts/YYYY-MM-DD.md`
- "Reflect" button sends the day's log to Claude Opus 4.7

## Run locally

```sh
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn app:app --reload --port 8000
```

Open http://localhost:8000.

## Files

- `app.py` — FastAPI app (all endpoints + Claude call)
- `static/index.html` — frontend (no build step)
- `thoughts/` — your daily logs as markdown (gitignored by default)
- `DEVELOPING.md` — notes on developing with Claude Code on the web
