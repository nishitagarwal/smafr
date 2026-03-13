"""
JARVIS Server — Intelligence Farm
FastAPI backend with WebSocket streaming for the mobile Jarvis UI.

Architecture:
  Browser <--WebSocket--> FastAPI <--streaming--> Claude API (Opus 4.6)
                                                      |
                                              web_search (server-side)
                                              code_execution (server-side)
                                              MCP integrations (via .mcp.json)
"""

import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

from farm.sunlight.context import JARVIS_SYSTEM
from farm.water.tools import JARVIS_TOOLS, get_tool_label

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)

app = FastAPI(title="JARVIS — Intelligence Farm")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

_api_key = os.environ.get("ANTHROPIC_API_KEY")
client = anthropic.AsyncAnthropic(api_key=_api_key) if _api_key else None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/")
async def root():
    index = static_dir / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return HTMLResponse(
        "<h1 style='font-family:monospace;color:#00d4ff;background:#0a0e1a;"
        "height:100vh;display:flex;align-items:center;justify-content:center;margin:0'>"
        "JARVIS online — UI not found. Place index.html in /static</h1>"
    )


@app.get("/health")
async def health():
    return {"status": "online", "model": "claude-opus-4-6"}


# ---------------------------------------------------------------------------
# WebSocket — main Jarvis interface
# ---------------------------------------------------------------------------


@app.websocket("/ws")
async def jarvis_ws(websocket: WebSocket):
    await websocket.accept()

    if not client:
        await websocket.send_json(
            {"type": "error", "content": "ANTHROPIC_API_KEY not set. Check your .env file."}
        )
        await websocket.close()
        return

    await websocket.send_json(
        {"type": "system", "content": "JARVIS online. All systems nominal."}
    )

    messages: list = []

    try:
        while True:
            raw = await websocket.receive_text()
            payload = json.loads(raw)

            # ── Clear history ──────────────────────────────────────────────
            if payload.get("type") == "clear":
                messages = []
                await websocket.send_json(
                    {"type": "system", "content": "Memory cleared. Ready for new mission."}
                )
                continue

            if payload.get("type") != "chat":
                continue

            user_text = payload.get("content", "").strip()
            if not user_text:
                continue

            messages.append({"role": "user", "content": user_text})

            # ── Streaming agentic loop ─────────────────────────────────────
            # Server-side tools (web_search, code_execution) are handled by
            # Anthropic's infrastructure. We just stream the results.
            # If stop_reason == "pause_turn", the server hit its iteration
            # limit — we re-send to continue automatically.

            working = messages.copy()
            MAX_CONTINUATIONS = 5

            try:
                for _ in range(MAX_CONTINUATIONS):
                    async with client.messages.stream(
                        model="claude-opus-4-6",
                        max_tokens=8096,
                        system=JARVIS_SYSTEM,
                        tools=JARVIS_TOOLS,
                        messages=working,
                        thinking={"type": "adaptive"},
                    ) as stream:

                        async for event in stream:
                            # Tool starting (web_search, code_execution, etc.)
                            if event.type == "content_block_start":
                                cb = event.content_block
                                if cb.type == "server_tool_use":
                                    meta = get_tool_label(cb.name)
                                    await websocket.send_json(
                                        {
                                            "type": "tool_start",
                                            "tool": cb.name,
                                            "label": meta["label"],
                                            "icon": meta["icon"],
                                        }
                                    )

                            # Text streaming
                            elif event.type == "content_block_delta":
                                d = event.delta
                                if d.type == "text_delta" and d.text:
                                    await websocket.send_json(
                                        {"type": "text", "content": d.text}
                                    )

                        final = await stream.get_final_message()

                    # Append full assistant turn (preserves tool result blocks)
                    working.append({"role": "assistant", "content": final.content})

                    # pause_turn = server-side tool loop hit iteration limit → continue
                    if final.stop_reason != "pause_turn":
                        break

                messages = working

            except anthropic.APIError as e:
                await websocket.send_json(
                    {"type": "error", "content": f"API error: {e}"}
                )
            except anthropic.AuthenticationError:
                await websocket.send_json(
                    {"type": "error", "content": "Invalid API key. Check ANTHROPIC_API_KEY."}
                )

            await websocket.send_json({"type": "done"})

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "content": str(e)})
        except Exception:
            pass
