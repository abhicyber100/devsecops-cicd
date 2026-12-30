from functools import wraps

from mcp.server import MCPServer

from app.mcp.security import authorize_tool


mcp = MCPServer("DevSecOps Security Server")


def require_tool_authorization(tool_name: str):
    """Enforce authorization before executing an MCP tool."""

    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            authorize_tool(tool_name)
            return function(*args, **kwargs)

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
