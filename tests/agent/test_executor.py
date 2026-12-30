import pytest

from unittest.mock import AsyncMock, patch

from app.agent.executor import (
    AgentToolExecutionError,
    execute_agent_tool,
)
from app.agent.config import MAX_AGENT_TOOL_CALLS
from app.mcp.security import ToolAuthorizationError


@pytest.mark.asyncio
async def test_approved_tool_executes_successfully():
    mock_result = type(
        "MockResult",
        (),
        {
            "is_error": False,
            "content": [
                type(
                    "MockText",
                    (),
                    {"text": '{"status": "healthy"}'},
                )()
            ],
        },
    )()

    with patch(
        "app.agent.executor.mcp.call_tool",
        new_callable=AsyncMock,
        return_value=mock_result,
    ):
        result = await execute_agent_tool(
            "get_security_status",
            {},
            0,
        )

    assert result == '{"status": "healthy"}'


@pytest.mark.asyncio
async def test_unapproved_tool_is_rejected():
    with pytest.raises(ToolAuthorizationError):
        await execute_agent_tool(
            "execute_command",
            {},
            0,
        )


@pytest.mark.asyncio
async def test_maximum_tool_calls_are_enforced():
    with pytest.raises(AgentToolExecutionError):
        await execute_agent_tool(
            "get_security_status",
            {},
            MAX_AGENT_TOOL_CALLS,
        )


@pytest.mark.asyncio
async def test_mcp_failure_returns_generic_error():
    with patch(
        "app.agent.executor.mcp.call_tool",
        new_callable=AsyncMock,
        side_effect=RuntimeError("Internal database details"),
    ):
        with pytest.raises(
            AgentToolExecutionError,
            match="Agent tool execution failed",
        ) as error:
            await execute_agent_tool(
                "get_security_status",
                {},
                0,
            )

    assert "Internal database details" not in str(error.value)


@pytest.mark.asyncio
async def test_mcp_error_result_is_rejected():
    mock_result = type(
        "MockResult",
        (),
        {"is_error": True, "content": []},
    )()

    with patch(
        "app.agent.executor.mcp.call_tool",
        new_callable=AsyncMock,
        return_value=mock_result,
    ):
        with pytest.raises(AgentToolExecutionError):
            await execute_agent_tool(
                "get_security_status",
                {},
                0,
            )
