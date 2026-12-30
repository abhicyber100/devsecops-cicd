import asyncio
from contextlib import suppress

import pytest

from mcp import ClientSession
from mcp.shared.memory import create_client_server_memory_streams

from app.mcp.server import mcp


@pytest.mark.asyncio
async def test_mcp_protocol_initialization_discovery_and_execution():
    async with create_client_server_memory_streams() as (
        client_streams,
        server_streams,
    ):
        client_read, client_write = client_streams
        server_read, server_write = server_streams

        server = mcp._lowlevel_server

        server_task = asyncio.create_task(
            server.run(
                server_read,
                server_write,
                server.create_initialization_options(),
            )
        )

        try:
            async with ClientSession(
                client_read,
                client_write,
            ) as client:

                # Initialize the MCP protocol session.
                initialization = await client.initialize()

                assert initialization.server_info.name

                # Discover available MCP tools.
                tools = await client.list_tools()

                tool_names = {
                    tool.name for tool in tools.tools
                }

                assert tool_names == {"get_security_status"}

                # Execute the approved tool through MCP.
                result = await client.call_tool(
                    "get_security_status",
                    {},
                )

                assert result.is_error is False

                response_text = " ".join(
                    item.text
                    for item in result.content
                    if hasattr(item, "text")
                )

                assert "DevSecOps Demo API" in response_text
                assert "healthy" in response_text

        finally:
            server_task.cancel()

            with suppress(asyncio.CancelledError):
                await server_task
