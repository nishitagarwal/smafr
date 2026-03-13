#!/usr/bin/env python3
"""
Intelligence Farm — JARVIS Entry Point

Usage:
  python run.py

Then open in your mobile browser:
  http://<your-machine-ip>:7777
"""

import os
import socket
import subprocess
import sys


def get_local_ip() -> str:
    """Get the machine's local network IP (for mobile access)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "localhost"
    finally:
        s.close()


def ensure_deps():
    """Install requirements if missing."""
    try:
        import anthropic  # noqa: F401
        import fastapi    # noqa: F401
        import uvicorn    # noqa: F401
    except ImportError:
        print("📦  Installing dependencies…")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            cwd=os.path.dirname(__file__),
        )


def main():
    # Load .env if present
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    print("🌱  Intelligence Farm — JARVIS")
    print("━" * 40)

    # Check API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("⚠   ANTHROPIC_API_KEY not set.")
        print("    Copy .env.example → .env and add your key:")
        print("    ANTHROPIC_API_KEY=sk-ant-...")
        sys.exit(1)

    ensure_deps()

    import uvicorn

    port = int(os.environ.get("JARVIS_PORT", 7777))
    local_ip = get_local_ip()

    print(f"🤖  JARVIS online")
    print(f"    Local:   http://localhost:{port}")
    print(f"    Mobile:  http://{local_ip}:{port}")
    print("    Press Ctrl+C to shutdown")
    print("━" * 40)

    uvicorn.run(
        "jarvis_server:app",
        host="0.0.0.0",
        port=port,
        reload=False,
        log_level="warning",
    )


if __name__ == "__main__":
    main()
