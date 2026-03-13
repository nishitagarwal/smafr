"""
Seeds Module — Agent Templates
JARVIS seed: the blueprint that grows into a full intelligence system.
"""

JARVIS_SEED = {
    "name": "jarvis",
    "version": "1.0.0",
    "model": "claude-opus-4-6",
    "description": (
        "JARVIS — Just A Rather Very Intelligent System. "
        "A mobile-first AI assistant that connects to everything via web search, "
        "code execution, and MCP integrations."
    ),
    "capabilities": [
        "web_search",        # Real-time web information
        "code_execution",    # Python sandbox
        "mcp_integrations",  # Calendar, email, smart home, GitHub, etc.
        "multi_turn_memory", # Full conversation context
        "adaptive_thinking", # Claude's internal reasoning
    ],
    "personality": "efficient, witty, action-oriented",
    "mobile_optimized": True,
    "context_module": "farm.sunlight.context",
    "tools_module": "farm.water.tools",
    "server_module": "jarvis_server",
}
