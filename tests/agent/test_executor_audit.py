from unittest.mock import patch

import pytest

from app.agent.executor import execute_agent_tool
from app.mcp.security import ToolAuthorizationError


@pytest.mark.asyncio
async def test_approved_tool_uses_mcp_audit_logging():
    with patch("app.mcp.server.log_tool_event") as audit:
        await execute_agent_tool(
            "get_security_status",
            {},
            0,
        )

    assert audit.call_args_list == [
        (("get_security_status", "authorized"),),
        (("get_security_status", "completed"),),
    ]


@pytest.mark.asyncio
async def test_unauthorized_tool_does_not_execute():
    with patch("app.agent.executor.mcp.call_tool") as tool_call:
        with pytest.raises(ToolAuthorizationError):
            await execute_agent_tool(
                "execute_command",
                {},
                0,
            )

    tool_call.assert_not_called()
