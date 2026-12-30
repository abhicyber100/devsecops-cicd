from app.agent.config import MAX_AGENT_TOOL_CALLS
from app.agent.security import authorize_agent_tool
from app.mcp.server import mcp


class AgentToolExecutionError(RuntimeError):
    """Raised when an agent tool execution fails."""


async def execute_agent_tool(
    tool_name: str,
    arguments: dict,
    call_count: int,
) -> str:
    """Execute an explicitly authorized MCP tool."""

    if call_count >= MAX_AGENT_TOOL_CALLS:
        raise AgentToolExecutionError(
            "Maximum agent tool calls exceeded"
        )

    authorize_agent_tool(tool_name)

    try:
        result = await mcp.call_tool(
            tool_name,
            arguments,
        )
    except Exception:
        raise AgentToolExecutionError(
            "Agent tool execution failed"
        ) from None

    if result.is_error:
        raise AgentToolExecutionError(
            "Agent tool execution failed"
        )

    response = []

    for item in result.content:
        if hasattr(item, "text"):
            response.append(item.text)

    return "\n".join(response)
