from collections.abc import Mapping
from typing import Any


class ToolInputValidationError(ValueError):
    """Raised when MCP tool arguments fail strict validation."""


def validate_tool_arguments(
    arguments: dict[str, Any],
    allowed_arguments: set[str] | frozenset[str] = frozenset(),
    required_arguments: set[str] | frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Validate MCP tool arguments against an explicit allowlist."""

    if not isinstance(arguments, Mapping):
        raise ToolInputValidationError(
            "Tool arguments must be an object"
        )

    if not all(
        isinstance(name, str) and name.strip()
        for name in allowed_arguments
    ):
        raise ValueError("Invalid argument allowlist")

    if not required_arguments.issubset(allowed_arguments):
        raise ValueError(
            "Required arguments must be included in the allowlist"
        )

    unexpected = set(arguments) - allowed_arguments

    if unexpected:
        raise ToolInputValidationError(
            "Unexpected tool arguments"
        )

    missing = required_arguments - set(arguments)

    if missing:
        raise ToolInputValidationError(
            "Required tool arguments are missing"
        )

    return dict(arguments)
