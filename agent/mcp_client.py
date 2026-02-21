from typing import Optional, Any

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from mcp.types import CallToolResult, TextContent, GetPromptResult, ReadResourceResult, Resource, TextResourceContents, BlobResourceContents, Prompt
from pydantic import AnyUrl


class MCPClient:
    """Handles MCP server connection and tool execution"""

    def __init__(self, mcp_server_url: str) -> None:
        self.mcp_server_url = mcp_server_url
        self.session: Optional[ClientSession] = None
        self._streams_context = None
        self._session_context = None

    async def __aenter__(self):
        # Connect to MCP server and initialize session
        self._streams_context = streamablehttp_client(self.mcp_server_url)
        read_stream, write_stream, _ = await self._streams_context.__aenter__()
        self._session_context = ClientSession(read_stream, write_stream)
        self.session = await self._session_context.__aenter__()
        result = await self.session.initialize()
        print("MCP server capabilities:", result)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        # Shutdown session and streams
        if self.session and self._session_context:
            await self._session_context.__aexit__(exc_type, exc_val, exc_tb)
        if self._streams_context:
            await self._streams_context.__aexit__(exc_type, exc_val, exc_tb)

    async def get_tools(self) -> list[dict[str, Any]]:
        """Get available tools from MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected. Call connect() first.")
        tools = await self.session.list_tools()
        # Return tools as list of dicts per DIAL spec
        return [tool.schema for tool in tools]

    async def call_tool(self, tool_name: str, tool_args: dict[str, Any]) -> Any:
        """Call a specific tool on the MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected. Call connect() first.")
        result = await self.session.call_tool(tool_name, tool_args)
        return result

    async def get_prompts(self) -> list[dict[str, Any]]:
        """Get available prompts from MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected. Call connect() first.")
        prompts = await self.session.list_prompts()
        return [prompt.schema for prompt in prompts]

    async def get_resources(self) -> list[dict[str, Any]]:
        """Get available resources from MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected. Call connect() first.")
        resources = await self.session.list_resources()
        return [resource.schema for resource in resources]
