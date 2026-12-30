from collections.abc import Mapping
from typing import Any

from app.agent.config import MAX_AGENT_TASK_LENGTH
from app.agent.security import AGENT_ALLOWED_TOOLS


class AgentInputValidationError(ValueError):
    """Raised when an agent task fails validation."""


def validate_agent_task(task: str) -> str:
    """Validate and normalize an agent task."""

    if not isinstance(task, str):
        raise AgentInputValidationError(
            "Agent task must be a string"
        )

    task = task.strip()

    if not task:
        raise AgentInputValidationError(
            "Agent task cannot be empty"
        )

    if len(task) > MAX_AGENT_TASK_LENGTH:
        raise AgentInputValidationError(
            "Agent task exceeds maximum allowed length"
        )

    return task


def validate_agent_tool_request(
    request: dict[str, Any],
) -> dict[str, Any]:
    """Validate a model-generated agent tool request."""

    if not isinstance(request, Mapping):
        raise AgentInputValidationError(
            "Tool request must be an object"
        )

    if set(request) != {"tool_name", "arguments"}:
        raise AgentInputValidationError(
            "Invalid tool request fields"
        )

    tool_name = request["tool_name"]
    arguments = request["arguments"]

    if not isinstance(tool_name, str) or not tool_name.strip():
        raise AgentInputValidationError(
            "Invalid tool name"
        )

    if tool_name not in AGENT_ALLOWED_TOOLS:
        raise AgentInputValidationError(
            "Tool is not approved for agent execution"
        )

    if not isinstance(arguments, dict):
        raise AgentInputValidationError(
            "Tool arguments must be an object"
        )

    if arguments:
        raise AgentInputValidationError(
            "Unexpected tool arguments"
        )

    return {
        "tool_name": tool_name,
        "arguments": {},
    }
