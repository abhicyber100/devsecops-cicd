from collections.abc import Collection


ALLOWED_TOOLS = frozenset({
    "get_security_status",
})


class ToolAuthorizationError(PermissionError):
    """Raised when an MCP tool is not authorized."""


def authorize_tool(
    tool_name: str,
    allowed_tools: Collection[str] = ALLOWED_TOOLS,
) -> None:
    """Allow only tools explicitly present in the server-side allowlist."""

    if not isinstance(tool_name, str) or not tool_name.strip():
        raise ToolAuthorizationError("Invalid tool name")

    if tool_name not in allowed_tools:
        raise ToolAuthorizationError("Tool execution not authorized")
