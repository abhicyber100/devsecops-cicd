import pytest

from app.agent.config import MAX_AGENT_TASK_LENGTH
from app.agent.validation import (
    AgentInputValidationError,
    validate_agent_task,
    validate_agent_tool_request,
)


def test_valid_task_is_accepted():
    assert validate_agent_task("Check application security") == (
        "Check application security"
    )


def test_task_whitespace_is_trimmed():
    assert validate_agent_task("  Check security  ") == (
        "Check security"
    )


def test_empty_task_is_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_task("")


def test_whitespace_task_is_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_task("   ")


def test_non_string_task_is_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_task(123)


def test_oversized_task_is_rejected():
    task = "A" * (MAX_AGENT_TASK_LENGTH + 1)

    with pytest.raises(AgentInputValidationError):
        validate_agent_task(task)


def test_maximum_length_task_is_accepted():
    task = "A" * MAX_AGENT_TASK_LENGTH

    assert validate_agent_task(task) == task


def test_approved_tool_request_is_accepted():
    request = {
        "tool_name": "get_security_status",
        "arguments": {},
    }

    assert validate_agent_tool_request(request) == request


def test_unapproved_tool_request_is_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_tool_request({
            "tool_name": "execute_command",
            "arguments": {},
        })


def test_unexpected_request_field_is_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_tool_request({
            "tool_name": "get_security_status",
            "arguments": {},
            "command": "whoami",
        })


def test_non_object_request_is_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_tool_request("get_security_status")


def test_non_object_arguments_are_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_tool_request({
            "tool_name": "get_security_status",
            "arguments": "invalid",
        })


def test_unexpected_arguments_are_rejected():
    with pytest.raises(AgentInputValidationError):
        validate_agent_tool_request({
            "tool_name": "get_security_status",
            "arguments": {"command": "whoami"},
        })
