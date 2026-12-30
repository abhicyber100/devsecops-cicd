import pytest

from app.agent.security import (
    AGENT_ALLOWED_TOOLS,
    authorize_agent_tool,
)
from app.mcp.security import ToolAuthorizationError


def test_approved_agent_tool_is_authorized():
    assert authorize_agent_tool("get_security_status") is None


def test_unapproved_agent_tool_is_rejected():
    with pytest.raises(ToolAuthorizationError):
        authorize_agent_tool("execute_command")


def test_empty_tool_name_is_rejected():
    with pytest.raises(ToolAuthorizationError):
        authorize_agent_tool("")


def test_whitespace_tool_name_is_rejected():
    with pytest.raises(ToolAuthorizationError):
        authorize_agent_tool("   ")


def test_agent_allowlist_is_immutable():
    assert isinstance(AGENT_ALLOWED_TOOLS, frozenset)
