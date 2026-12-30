import logging


logger = logging.getLogger("devsecops.mcp.audit")


def log_tool_event(
    tool_name: str,
    outcome: str,
) -> None:
    """Record an MCP tool authorization or execution event."""

    allowed_outcomes = {
        "authorized",
        "rejected",
        "failed",
        "completed",
    }

    if outcome not in allowed_outcomes:
        raise ValueError("Invalid audit event outcome")

    logger.info(
        "MCP tool event: tool=%s outcome=%s",
        tool_name,
        outcome,
    )
