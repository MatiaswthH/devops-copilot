"""Cliente MCP: levanta el servidor de tools y lo expone al agente.

El servidor corre como un subproceso y se le habla por stdin/stdout
(transporte `stdio`): no hay red ni puerto de por medio. Se lanza con el
mismo intérprete que corre el agente y con `cwd` en `mcp-server/`, que es
desde donde `server.py` resuelve sus imports (`from src...`).
"""

import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_DIR = Path(__file__).resolve().parent.parent / "mcp-server"


def server_params() -> StdioServerParameters:
    """Cómo arrancar el servidor MCP de este repo."""
    return StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
        cwd=str(SERVER_DIR),
    )


@asynccontextmanager
async def connect() -> AsyncIterator[ClientSession]:
    """Sesión MCP lista para usar: `async with connect() as session:`."""
    async with stdio_client(server_params()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def _smoke_test() -> None:
    """Valida el transporte sin LLM: descubre las tools y llama una."""
    async with connect() as session:
        tools = (await session.list_tools()).tools
        print(f"El servidor expone {len(tools)} tools:\n")
        for tool in tools:
            params = ", ".join(tool.inputSchema.get("properties", {}))
            print(f"  - {tool.name}({params})")
            print(f"      {(tool.description or '').splitlines()[0]}")

        print("\nLlamando get_pods(namespace='demo')...")
        result = await session.call_tool("get_pods", {"namespace": "demo"})
        for block in result.content:
            print(getattr(block, "text", block))


if __name__ == "__main__":
    import asyncio

    asyncio.run(_smoke_test())
