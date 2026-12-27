"""A read-only MCP server for two fictional seed packets."""

from dataclasses import dataclass
from typing import Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

server = FastMCP("Seed shelf")


@dataclass(frozen=True)
class Packet:
    variety: str
    shelf: int


PACKETS = {"S1": Packet("Basil", 3), "S2": Packet("Sage", 7)}


@server.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def find_packet(code: Literal["S1", "S2"]) -> Packet:
    """Return the variety and shelf number for a sample packet code (S1 or S2)."""
    return PACKETS[code]


if __name__ == "__main__":
    server.run(transport="stdio")
