from app.mcp.security import ToolAuthorizationError


AGENT_ALLOWED_TOOLS = frozenset({
    "get_security_status",
})


def authorize_agent_tool(tool_name: str) -> None:
    """Allow only explicitly approved tools for the AI agent."""

    if not isinstance(tool_name, str) or not tool_name.strip():
        raise ToolAuthorizationError("Invalid agent tool name")

    if tool_name not in AGENT_ALLOWED_TOOLS:
        raise ToolAuthorizationError(
            "Agent tool execution not authorized"
        )
