"""Grafo de razonamiento del agente: el ciclo decidir -> actuar -> observar."""

import asyncio

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from typing_extensions import Annotated, TypedDict

from mcp_client import connect
from prompts import SYSTEM_PROMPT

MODEL = "qwen2.5:3b"


class State(TypedDict):
    """Lo único que circula por el grafo: la conversación.

    `add_messages` hace que cada nodo acumule mensajes en vez de pisarlos.
    """

    messages: Annotated[list, add_messages]


def build_graph(tools):
    """Dos nodos y una condición: eso es el agente."""
    llm = ChatOllama(model=MODEL, temperature=0).bind_tools(tools)

    def nodo_llm(state: State) -> dict:
        return {"messages": [llm.invoke(state["messages"])]}

    def decidir(state: State) -> str:
        """¿El modelo pidió una herramienta, o ya tiene la respuesta?"""
        return "tools" if state["messages"][-1].tool_calls else END

    grafo = StateGraph(State)
    grafo.add_node("llm", nodo_llm)
    grafo.add_node("tools", ToolNode(tools))

    grafo.add_edge(START, "llm")
    grafo.add_conditional_edges("llm", decidir, {"tools": "tools", END: END})
    grafo.add_edge("tools", "llm")  # el resultado vuelve al modelo

    return grafo.compile()


def _texto(content) -> str:
    """El contenido puede venir como string o como lista de bloques."""
    if isinstance(content, list):
        content = " ".join(
            b.get("text", "") if isinstance(b, dict) else str(b) for b in content
        )
    return " ".join(str(content).split())


def _mostrar(msg) -> None:
    """Traza legible de cada paso del grafo."""
    tipo = msg.__class__.__name__
    if getattr(msg, "tool_calls", None):
        for tc in msg.tool_calls:
            print(f"  [{tipo}] PIDE -> {tc['name']}({tc['args']})")
    elif tipo == "ToolMessage":
        print(f"  [{tipo}] {msg.name} DEVUELVE -> {_texto(msg.content)[:200]}")
    elif msg.content:
        print(f"  [{tipo}] {_texto(msg.content)}")


async def diagnosticar(pregunta: str, solo: list[str] | None = None) -> None:
    async with connect() as session:
        tools = await load_mcp_tools(session)
        if solo:
            tools = [t for t in tools if t.name in solo]

        print(f"Tools disponibles: {[t.name for t in tools]}")
        print(f"Pregunta: {pregunta}\n")

        app = build_graph(tools)
        estado = {"messages": [SystemMessage(SYSTEM_PROMPT), HumanMessage(pregunta)]}

        vistos = 0
        async for snapshot in app.astream(
            estado, stream_mode="values", config={"recursion_limit": 12}
        ):
            for msg in snapshot["messages"][vistos:]:
                _mostrar(msg)
            vistos = len(snapshot["messages"])


if __name__ == "__main__":
    import sys

    pregunta = sys.argv[1] if len(sys.argv) > 1 else "Como esta la aplicacion healthy-app?"
    solo = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    asyncio.run(diagnosticar(pregunta, solo))
