import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

MODEL_NAME = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")

SERVER_PATH = Path(__file__).parent / "mcp_server.py"


async def main() -> None:
    client = MultiServerMCPClient(
        {
            "demo": {
                "command": sys.executable,
                "args": [str(SERVER_PATH)],
                "transport": "stdio",
            }
        }
    )

    # ── 1. Tools ─────────────────────────────────────────────────────────────
    tools = await client.get_tools()
    print(f"Tools descubiertas ({len(tools)}):")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description.strip().splitlines()[0]}")
    print()

    # ── 2. Resources ─────────────────────────────────────────────────────────
    recursos_estaticos = await client.get_resources("demo")
    print(f"Resources estáticos descubiertos ({len(recursos_estaticos)}):")
    for recurso in recursos_estaticos:
        uri = recurso.metadata.get("uri")
        print(f"  - {uri}: {recurso.as_string()!r}")
    print()

    recurso_dinamico = await client.get_resources("demo", uris="saludo://Juana")
    print("Resource templado (saludo://Juana):")
    print(f"  {recurso_dinamico[0].as_string()}")
    print()

    # ── 3. Prompts ───────────────────────────────────────────────────────────
    prompt_mensajes = await client.get_prompt(
        "demo", "explicar_concepto", arguments={"concepto": "MCP"}
    )
    print("Prompt 'explicar_concepto' renderizado por el servidor:")
    for mensaje in prompt_mensajes:
        print(f"  [{mensaje.type}] {mensaje.content}")
    print()

    # ── 4. Agente con las tools ───────────────────────────────────────────────
    model = ChatAnthropic(model=MODEL_NAME)
    agent = create_agent(model, tools)

    print("Ejecutando el prompt 'explicar_concepto' contra el agente:")
    respuesta = await agent.ainvoke({"messages": prompt_mensajes})
    print(f"Respuesta: {respuesta['messages'][-1].content}")
    print("-" * 60)

    print("\nAhora escribí tus propias preguntas (o 'salir' para terminar).\n")
    while True:
        pregunta = input("Pregunta: ").strip()
        if not pregunta or pregunta.lower() in {"salir", "exit", "quit"}:
            break
        respuesta = await agent.ainvoke({"messages": [("user", pregunta)]})
        ultimo_mensaje = respuesta["messages"][-1]
        print(f"Respuesta: {ultimo_mensaje.content}")
        print("-" * 60)


if __name__ == "__main__":
    asyncio.run(main())
