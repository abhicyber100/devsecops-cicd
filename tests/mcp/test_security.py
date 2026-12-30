import pytest

from app.mcp.security import (
    ALLOWED_TOOLS,
    ToolAuthorizationError,
    authorize_tool,
)
from app.mcp.server import (
    mcp,
    require_tool_authorization,
)


def test_allowed_tool_is_authorized():
    assert authorize_tool("get_security_status") is None


def test_unlisted_tool_is_rejected():
    with pytest.raises(ToolAuthorizationError):
        authorize_tool("execute_command")


def test_empty_tool_name_is_rejected():
    with pytest.raises(ToolAuthorizationError):
        authorize_tool("")


def test_whitespace_tool_name_is_rejected():
    with pytest.raises(ToolAuthorizationError):
        authorize_tool("   ")


def test_custom_allowlist_is_respected():
    assert authorize_tool(
        "read_report",
        allowed_tools={"read_report"},
    ) is None

    with pytest.raises(ToolAuthorizationError):
        authorize_tool(
            "execute_command",
            allowed_tools={"read_report"},
        )


def test_default_allowlist_is_immutable():
    assert isinstance(ALLOWED_TOOLS, frozenset)


def test_decorator_blocks_unauthorized_tool():
    executed = False

    @require_tool_authorization("execute_command")
    def dangerous_tool():
        nonlocal executed
        executed = True

    with pytest.raises(ToolAuthorizationError):
        dangerous_tool()

    assert executed is False


def test_decorator_allows_authorized_tool():
    @require_tool_authorization("get_security_status")
    def safe_tool():
        return "executed"

    assert safe_tool() == "executed"


def test_only_approved_tools_are_registered():
    registered_tools = {
        tool.name
        for tool in mcp._tool_manager.list_tools()
    }

    assert registered_tools == ALLOWED_TOOLS

def test_mcp_server_defaults_to_stdio_transport():
    import inspect

    signature = inspect.signature(mcp.run)

    assert signature.parameters["transport"].default == "stdio"
