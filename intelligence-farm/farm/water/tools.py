"""
Water Module — Tools & Memory Systems
Tools are the water that nourishes agent growth. Each tool expands what the agent can reach.
"""

# Server-side tools hosted on Anthropic's infrastructure.
# Claude calls these directly — no client-side execution needed.
JARVIS_TOOLS = [
    {
        # Real-time web search with dynamic filtering (Opus 4.6 feature)
        "type": "web_search_20260209",
        "name": "web_search",
    },
    {
        # Python sandbox: pandas, numpy, matplotlib, scipy, and more pre-installed
        "type": "code_execution_20260120",
        "name": "code_execution",
    },
]

# Tool display metadata for the UI
TOOL_LABELS = {
    "web_search": {"label": "Searching the web", "icon": "🔍"},
    "bash": {"label": "Running code", "icon": "⚡"},
    "code_execution": {"label": "Executing code", "icon": "⚡"},
    "web_fetch": {"label": "Fetching page", "icon": "📄"},
    "str_replace_based_edit_tool": {"label": "Editing file", "icon": "✏️"},
    "memory": {"label": "Accessing memory", "icon": "🧠"},
}


def get_tool_label(tool_name: str) -> dict:
    return TOOL_LABELS.get(tool_name, {"label": tool_name.replace("_", " ").title(), "icon": "🔧"})
