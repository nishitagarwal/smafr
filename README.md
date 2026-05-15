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

## Deploy to Render (from your phone)

1. Open [render.com](https://render.com) in your phone browser → sign up with GitHub
2. Tap **New +** → **Blueprint**
3. Pick this repo, choose the branch you pushed (`claude/new-session-LiAog`
   for now, or `main` after merge)
4. Render finds `render.yaml` and proposes the `leverage-log` service
5. When prompted, paste your `ANTHROPIC_API_KEY` (get one at
   [console.anthropic.com](https://console.anthropic.com))
6. Tap **Apply** — wait ~3 minutes for the first build
7. Render gives you a URL like `https://leverage-log.onrender.com` — open it
   on your phone

### Caveat: free-tier filesystem is ephemeral

On Render's free plan, files vanish on every redeploy — your daily
`thoughts/*.md` won't survive a `git push`. For daily use, upgrade the
service to the **Starter** plan ($7/mo) and add a 1 GB disk ($1/mo):

```yaml
# in render.yaml, change:
plan: starter
# and add:
disk:
  name: thoughts
  mountPath: /opt/render/project/src/thoughts
  sizeGB: 1
```

## Files

- `app.py` — FastAPI app (all endpoints + Claude call)
- `static/index.html` — frontend (no build step)
- `thoughts/` — your daily logs as markdown (gitignored by default)
- `render.yaml` — Render deploy config
- `DEVELOPING.md` — notes on developing with Claude Code on the web
