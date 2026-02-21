import asyncio
import json
import os

from mcp import Resource
from mcp.types import Prompt

from agent.mcp_client import MCPClient
from agent.dial_client import DialClient
from agent.models.message import Message, Role
from agent.prompts import SYSTEM_PROMPT


# https://remote.mcpservers.org/fetch/mcp
# Pay attention that `fetch` doesn't have resources and prompts

async def main():
    # 1. Create MCP client and open connection to the MCP server
    mcp_server_url = "http://localhost:8005/mcp"
    async with MCPClient(mcp_server_url) as mcp_client:
        # 2. Get Available MCP Resources and print them
        resources = await mcp_client.get_resources()
        print("Available MCP Resources:", resources)
        # 3. Get Available MCP Tools, assign to `tools` variable, print tool as well
        tools = await mcp_client.get_tools()
        print("Available MCP Tools:", tools)
        # 4. Create DialClient
        api_key = os.environ.get("AZURE_OPENAI_API_KEY", "your-key")
        endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "your-endpoint")
        dial_client = DialClient(api_key, endpoint, tools, mcp_client)
        # 5. Create list with messages and add there SYSTEM_PROMPT with instructions to LLM
        messages = [Message(role=Role.SYSTEM, content=SYSTEM_PROMPT)]
        # 6. Add to messages Prompts from MCP server as User messages
        prompts = await mcp_client.get_prompts()
        for prompt in prompts:
            messages.append(Message(role=Role.USER, content=prompt.get("content", "")))
        # 7. Create console chat (infinite loop + ability to exit from chat + preserve message history after the call to dial client)
        print("\nUser Management Agent Chat. Type 'exit' to quit.")
        while True:
            user_input = input("You: ")
            if user_input.strip().lower() == "exit":
                print("Exiting chat.")
                break
            messages.append(Message(role=Role.USER, content=user_input))
            ai_message = await dial_client.get_completion(messages)
            messages.append(ai_message)


if __name__ == "__main__":
    asyncio.run(main())
