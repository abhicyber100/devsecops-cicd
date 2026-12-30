
import json
from unittest.mock import AsyncMock, patch

import pytest

from app.agent.service import (
    AgentServiceError,
    run_agent,
)
from app.agent.validation import AgentInputValidationError


@pytest.mark.asyncio
async def test_agent_returns_final_answer():
    response = json.dumps({
        "action": "final",
        "answer": "The application is secure.",
    })

    with patch(
        "app.agent.service.ask_agent_model",
        new_callable=AsyncMock,
        return_value=response,
    ):
        result = await run_agent("Explain application security")

    assert result == "The application is secure."


@pytest.mark.asyncio
async def test_agent_executes_approved_tool():
    response = json.dumps({
        "action": "tool",
        "tool_name": "get_security_status",
        "arguments": {},
    })

    with (
        patch(
            "app.agent.service.ask_agent_model",
            new_callable=AsyncMock,
            return_value=response,
        ),
        patch(
            "app.agent.service.execute_agent_tool",
            new_callable=AsyncMock,
            return_value='{"status": "healthy"}',
        ) as executor,
    ):
        result = await run_agent("Check security status")

    assert result == '{"status": "healthy"}'
    executor.assert_awaited_once_with(
        "get_security_status",
        {},
        call_count=0,
    )


@pytest.mark.asyncio
async def test_agent_rejects_unapproved_tool():
    response = json.dumps({
        "action": "tool",
        "tool_name": "execute_command",
        "arguments": {},
    })

    with (
        patch(
            "app.agent.service.ask_agent_model",
            new_callable=AsyncMock,
            return_value=response,
        ),
        pytest.raises(AgentInputValidationError),
    ):
        await run_agent("Run a system command")


@pytest.mark.asyncio
async def test_agent_rejects_invalid_json():
    with (
        patch(
            "app.agent.service.ask_agent_model",
            new_callable=AsyncMock,
            return_value="not-json",
        ),
        pytest.raises(AgentServiceError),
    ):
        await run_agent("Check security")


@pytest.mark.asyncio
async def test_agent_rejects_unsupported_action():
    response = json.dumps({
        "action": "execute",
    })

    with (
        patch(
            "app.agent.service.ask_agent_model",
            new_callable=AsyncMock,
            return_value=response,
        ),
        pytest.raises(AgentServiceError),
    ):
        await run_agent("Check security")


@pytest.mark.asyncio
async def test_agent_rejects_invalid_final_response():
    response = json.dumps({
        "action": "final",
        "answer": "",
    })

    with (
        patch(
            "app.agent.service.ask_agent_model",
            new_callable=AsyncMock,
            return_value=response,
        ),
        pytest.raises(AgentServiceError),
    ):
        await run_agent("Check security")

