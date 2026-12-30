import pytest

from mcp.server.mcpserver.exceptions import (
    ToolError,
    UnexpectedToolError,
)

from app.mcp.server import (
    SecureMCPServer,
    require_tool_authorization,
)


@pytest.mark.asyncio
async def test_unexpected_tool_exception_is_wrapped_safely():
    server = SecureMCPServer("Test Security Server")

    @server.tool()
    @require_tool_authorization("get_security_status")
    def failing_tool() -> dict:
        raise RuntimeError("internal-secret-database-error")

    with pytest.raises(UnexpectedToolError) as exc_info:
        await server.call_tool("failing_tool", {})

    assert "internal-secret-database-error" not in str(exc_info.value)
    assert "Error executing tool failing_tool" in str(exc_info.value)


@pytest.mark.asyncio
async def test_deliberate_tool_error_uses_safe_message():
    server = SecureMCPServer("Test Security Server")

    @server.tool()
    @require_tool_authorization("get_security_status")
    def failing_tool() -> dict:
        raise ToolError("Request could not be completed")

    with pytest.raises(ToolError) as exc_info:
        await server.call_tool("failing_tool", {})

    assert "Request could not be completed" in str(exc_info.value)
    assert "database-password" not in str(exc_info.value)
