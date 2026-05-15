"""Leverage Log — quick MVP.

Log thoughts throughout the day. Process them with Claude to surface
how you built leverage that day.

Run locally:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=sk-ant-...
    uvicorn app:app --reload --port 8000
Then open http://localhost:8000
"""

from __future__ import annotations

import os
from datetime import date, datetime
from pathlib import Path
from typing import Any

import anthropic
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

ROOT = Path(__file__).parent
THOUGHTS_DIR = ROOT / "thoughts"
THOUGHTS_DIR.mkdir(exist_ok=True)
INDEX_HTML = ROOT / "static" / "index.html"

app = FastAPI(title="Leverage Log")
client = anthropic.Anthropic()


SYSTEM_PROMPT = """You are a thoughtful reflection partner helping a builder
notice the leverage they built in a single day.

"Leverage" means actions whose value compounds beyond the moment:
- Systems or processes that will save future effort
- Skills or insights learned that transfer to future work
- Relationships, trust, or reputation strengthened
- Assets created (code, content, docs, knowledge) that keep working
- Decisions that unlock future optionality

You are given the raw, unfiltered thought log from one day. Read carefully.
Then produce a concise reflection with these sections:

## What you built today
A short paragraph naming the concrete artifacts or moves of the day.

## Leverage compounded
3-6 bullets, each naming a specific leverage point from the log. Be concrete:
quote or reference what was actually written. Skip generic platitudes.

## Patterns worth noticing
1-3 bullets on themes, tensions, or repeated moves across the day.

## Tomorrow's question
One sharp question worth carrying into tomorrow.

Keep it tight. The reader is the person who wrote the log — they don't need
their own thoughts re-explained back. Surface what they might miss."""


class ThoughtIn(BaseModel):
    text: str


def thought_file(d: date) -> Path:
    return THOUGHTS_DIR / f"{d.isoformat()}.md"


def read_day(d: date) -> str:
    f = thought_file(d)
    if not f.exists():
        return ""
    return f.read_text(encoding="utf-8")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(INDEX_HTML)


@app.get("/api/today")
def get_today() -> dict[str, Any]:
    today = date.today()
    return {"date": today.isoformat(), "log": read_day(today)}


@app.get("/api/days")
def list_days() -> dict[str, list[str]]:
    days = sorted(
        (p.stem for p in THOUGHTS_DIR.glob("*.md")),
        reverse=True,
    )
    return {"days": days}


@app.get("/api/day/{day}")
def get_day(day: str) -> dict[str, Any]:
    try:
        d = date.fromisoformat(day)
    except ValueError:
        raise HTTPException(400, "bad date")
    return {"date": d.isoformat(), "log": read_day(d)}


@app.post("/api/thought")
def add_thought(t: ThoughtIn) -> dict[str, Any]:
    text = t.text.strip()
    if not text:
        raise HTTPException(400, "empty thought")
    today = date.today()
    f = thought_file(today)
    ts = datetime.now().strftime("%H:%M")
    entry = f"\n## {ts}\n\n{text}\n"
    with f.open("a", encoding="utf-8") as fh:
        fh.write(entry)
    return {"ok": True, "date": today.isoformat(), "log": read_day(today)}


@app.post("/api/process/{day}")
def process_day(day: str) -> JSONResponse:
    try:
        d = date.fromisoformat(day)
    except ValueError:
        raise HTTPException(400, "bad date")

    log = read_day(d)
    if not log.strip():
        raise HTTPException(400, "no thoughts logged for that day")

    user_prompt = f"Thought log for {d.isoformat()}:\n\n{log}"

    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    ) as stream:
        final = stream.get_final_message()

    reflection = next(
        (b.text for b in final.content if b.type == "text"),
        "",
    )
    return JSONResponse({"date": d.isoformat(), "reflection": reflection})


@app.get("/api/healthz")
def healthz() -> dict[str, Any]:
    return {
        "ok": True,
        "api_key_set": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "thoughts_dir": str(THOUGHTS_DIR),
    }
