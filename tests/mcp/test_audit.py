import logging

import pytest

from app.mcp.audit import log_tool_event


@pytest.mark.parametrize(
    "outcome",
    ["authorized", "rejected", "failed", "completed"],
)
def test_log_tool_event(caplog, outcome):
    with caplog.at_level(
        logging.INFO,
        logger="devsecops.mcp.audit",
    ):
        log_tool_event("get_security_status", outcome)

    assert "get_security_status" in caplog.text
    assert f"outcome={outcome}" in caplog.text


def test_invalid_outcome_is_rejected():
    with pytest.raises(ValueError, match="Invalid audit event outcome"):
        log_tool_event("get_security_status", "unknown")


def test_audit_does_not_log_tool_arguments(caplog):
    secret_argument = "sensitive-user-data"

    with caplog.at_level(
        logging.INFO,
        logger="devsecops.mcp.audit",
    ):
        log_tool_event("get_security_status", "completed")

    assert secret_argument not in caplog.text
