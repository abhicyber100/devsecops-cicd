import pytest

from app.mcp.validation import (
    ToolInputValidationError,
    validate_tool_arguments,
)


def test_empty_arguments_are_accepted():
    assert validate_tool_arguments({}) == {}


def test_unexpected_arguments_are_rejected():
    with pytest.raises(
        ToolInputValidationError,
        match="Unexpected tool arguments",
    ):
        validate_tool_arguments(
            {"unexpected": "value"},
            allowed_arguments=frozenset(),
        )


def test_allowed_arguments_are_accepted():
    result = validate_tool_arguments(
        {"query": "security"},
        allowed_arguments={"query"},
    )

    assert result == {"query": "security"}


def test_missing_required_arguments_are_rejected():
    with pytest.raises(
        ToolInputValidationError,
        match="Required tool arguments are missing",
    ):
        validate_tool_arguments(
            {},
            allowed_arguments={"query"},
            required_arguments={"query"},
        )


def test_non_mapping_arguments_are_rejected():
    with pytest.raises(
        ToolInputValidationError,
        match="Tool arguments must be an object",
    ):
        validate_tool_arguments(
            ["unexpected"],
        )


def test_required_arguments_must_be_allowed():
    with pytest.raises(
        ValueError,
        match="Required arguments must be included",
    ):
        validate_tool_arguments(
            {},
            allowed_arguments={"query"},
            required_arguments={"command"},
        )


def test_invalid_allowlist_is_rejected():
    with pytest.raises(
        ValueError,
        match="Invalid argument allowlist",
    ):
        validate_tool_arguments(
            {},
            allowed_arguments={""},
        )
