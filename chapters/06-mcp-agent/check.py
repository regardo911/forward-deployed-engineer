# chapter 6 state, unchanged to the end of the book
"""Call one MCP tool directly, with no Claude in the loop.
Usage: python check.py lookup_load L1099"""
import asyncio
import sys
from mcp import Client
from mcp.client.stdio import stdio_client
from mcp_types import TextContent
from agent import server_params


async def main(name, ref):
    async with Client(stdio_client(server_params())) as c:
        tools = (await c.list_tools()).tools
        tool = next(t for t in tools if t.name == name)
        arg = next(iter(tool.input_schema["properties"]))
        out = await c.call_tool(name, {arg: ref})
    flag = " is_error=True" if out.is_error else ""
    print(f'{name}("{ref}") ->{flag}')
    for b in out.content:
        if isinstance(b, TextContent):
            print("  " + b.text.replace("\n", "\n  "))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
