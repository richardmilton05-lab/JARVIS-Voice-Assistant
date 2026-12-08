"""
JARVIS desktop skills exposed as OpenJarvis tools.

Registering these lets OpenJarvis agents control this PC through the
same automation functions the voice commands already use.
"""

from datetime import datetime

from openjarvis.core.registry import ToolRegistry
from openjarvis.core.types import ToolResult
from openjarvis.tools._stubs import BaseTool, ToolSpec

from assistant import automation


def _query_spec(name, description):
    return ToolSpec(
        name=name,
        description=description,
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to search for."}
            },
            "required": ["query"],
        },
        category="jarvis_desktop",
    )


def _ok(name, text, success=True):
    return ToolResult(tool_name=name, content=text, success=success)


@ToolRegistry.register("jarvis_open_app")
class OpenAppTool(BaseTool):
    tool_id = "jarvis_open_app"

    @property
    def spec(self):
        return ToolSpec(
            name=self.tool_id,
            description=(
                "Open a desktop application on the user's Windows PC. Known apps: "
                + ", ".join(automation.APPS)
            ),
            parameters={
                "type": "object",
                "properties": {"app": {"type": "string", "description": "App name."}},
                "required": ["app"],
            },
            category="jarvis_desktop",
        )

    def execute(self, **params):
        app = str(params.get("app", "")).lower().strip()
        if automation.open_app(app):
            return _ok(self.tool_id, f"Opened {app}.")
        return _ok(self.tool_id, f"Could not find an app called {app}.", False)


@ToolRegistry.register("jarvis_open_website")
class OpenWebsiteTool(BaseTool):
    tool_id = "jarvis_open_website"

    @property
    def spec(self):
        return ToolSpec(
            name=self.tool_id,
            description=(
                "Open a website in the browser. Known sites: "
                + ", ".join(automation.WEBSITES)
            ),
            parameters={
                "type": "object",
                "properties": {"site": {"type": "string", "description": "Site name."}},
                "required": ["site"],
            },
            category="jarvis_desktop",
        )

    def execute(self, **params):
        site = str(params.get("site", "")).lower().strip()
        if automation.open_website(site):
            return _ok(self.tool_id, f"Opened {site}.")
        return _ok(self.tool_id, f"Unknown website {site}.", False)


def _search_tool(tool_id, description, func):
    class _SearchTool(BaseTool):
        @property
        def spec(self):
            return _query_spec(tool_id, description)

        def execute(self, **params):
            query = str(params.get("query", "")).strip()
            if not query:
                return _ok(tool_id, "No query given.", False)
            func(query)
            return _ok(tool_id, f"Opened search results for {query}.")

    _SearchTool.tool_id = tool_id
    _SearchTool.__name__ = f"{tool_id.title().replace('_', '')}Tool"
    return ToolRegistry.register(tool_id)(_SearchTool)


_search_tool("jarvis_google_search", "Open a Google search in the browser.", automation.google_search)
_search_tool("jarvis_youtube_search", "Open a YouTube search in the browser.", automation.youtube_search)
_search_tool("jarvis_github_search", "Open a GitHub search in the browser.", automation.github_search)


@ToolRegistry.register("jarvis_current_time")
class CurrentTimeTool(BaseTool):
    tool_id = "jarvis_current_time"

    @property
    def spec(self):
        return ToolSpec(
            name=self.tool_id,
            description="Get the current local date and time.",
            parameters={"type": "object", "properties": {}},
            category="jarvis_desktop",
        )

    def execute(self, **params):
        return _ok(self.tool_id, datetime.now().strftime("%A %d %B %Y, %I:%M %p"))


JARVIS_TOOLS = [
    "jarvis_open_app",
    "jarvis_open_website",
    "jarvis_google_search",
    "jarvis_youtube_search",
    "jarvis_github_search",
    "jarvis_current_time",
]
