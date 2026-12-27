"""Exercise the sample server over stdio, locally unless --ssh is requested."""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(remote: bool) -> None:
    if remote:
        agent = os.environ.get("SSH_AUTH_SOCK")
        params = StdioServerParameters(
            command="ssh",
            args=["-T", "seed-mcp"],
            env={"SSH_AUTH_SOCK": agent} if agent else {},
        )
    else:
        params = StdioServerParameters(
            command=sys.executable,
            args=["-I", str(Path(__file__).with_name("server.py"))],
        )

    async with (
        asyncio.timeout(30),
        stdio_client(params) as streams,
        ClientSession(*streams) as client,
    ):
        await client.initialize()
        (tool,) = (await client.list_tools()).tools
        assert tool.name == "find_packet"
        assert tool.annotations and tool.annotations.readOnlyHint is True
        assert tool.inputSchema["properties"]["code"]["enum"] == ["S1", "S2"]
        good = await client.call_tool(tool.name, {"code": "S1"})
        assert not good.isError
        assert good.structuredContent == {"variety": "Basil", "shelf": 3}
        bad = await client.call_tool(tool.name, {"code": "S9"})
        assert bad.isError
    print("Passed discovery, lookup and invalid input")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ssh", action="store_true", help="Use SSH alias seed-mcp")
    if not __debug__:
        parser.error("Run with assertions enabled")
    asyncio.run(check(parser.parse_args().ssh))
