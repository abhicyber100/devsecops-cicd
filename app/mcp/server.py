from functools import wraps

from mcp.server import MCPServer

from app.mcp.audit import log_tool_event
from app.mcp.security import (
    ToolAuthorizationError,
    authorize_tool,
)
from app.mcp.validation import (
    ToolInputValidationError,
    validate_tool_arguments,
)


TOOL_ARGUMENTS = {
    "get_security_status": frozenset(),
}


class SecureMCPServer(MCPServer):
    """MCP server with strict application-level input validation."""

    async def call_tool(
        self,
        name: str,
        arguments: dict,
        context=None,
    ):
        allowed_arguments = TOOL_ARGUMENTS.get(name)

        if allowed_arguments is not None:
            try:
                validate_tool_arguments(
                    arguments,
                    allowed_arguments=allowed_arguments,
                )
            except ToolInputValidationError:
                log_tool_event(name, "rejected")
                raise

        return await super().call_tool(
            name,
            arguments,
            context,
        )


mcp = SecureMCPServer("DevSecOps Security Server")


def require_tool_authorization(tool_name: str):
    """Authorize and audit MCP tool execution."""

    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            try:
                authorize_tool(tool_name)
                log_tool_event(tool_name, "authorized")
            except ToolAuthorizationError:
                log_tool_event(tool_name, "rejected")
                raise

            try:
                result = function(*args, **kwargs)
            except Exception:
                log_tool_event(tool_name, "failed")
                raise

            log_tool_event(tool_name, "completed")
            return result

        return wrapper

    return decorator


@mcp.tool()
@require_tool_authorization("get_security_status")
def get_security_status() -> dict:
    """Return the security status of the DevSecOps demo application."""

    return {
        "application": "DevSecOps Demo API",
        "status": "healthy",
        "security_checks": {
            "authentication": "enabled",
            "rate_limiting": "enabled",
            "security_headers": "enabled",
            "llm_prompt_validation": "enabled",
            "rag_document_validation": "enabled",
        },
    }


if __name__ == "__main__":
    mcp.run()
