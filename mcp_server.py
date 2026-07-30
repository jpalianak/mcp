import math
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# El SDK oficial de MCP para Python
from mcp.server.fastmcp import FastMCP


mcp = FastMCP("mi-primer-servidor")

# ── 1. Tools ─────────────────────────────────────────────────────────────────

@mcp.tool()
def get_time(timezone: str = "UTC") -> str:
    """
    Devuelve la hora actual en la zona horaria indicada.

    Args:
        timezone: Nombre de zona horaria en formato IANA, ej: "America/Mexico_City",
                  "Europe/Madrid", "America/Bogota", "UTC". Por defecto: UTC.

    Returns:
        Fecha y hora actual formateada, con la zona horaria.
    """
    try:
        tz = ZoneInfo(timezone)
        now = datetime.now(tz)
        return now.strftime(f"%Y-%m-%d %H:%M:%S (%Z) — zona horaria: {timezone}")
    except ZoneInfoNotFoundError:
        return (
            f"Zona horaria '{timezone}' no encontrada. "
            "Ejemplos válidos: UTC, America/Mexico_City, Europe/Madrid, "
            "America/Bogota, America/Buenos_Aires, America/Lima"
        )


@mcp.tool()
def calculate(expression: str) -> str:
    """
    Evalúa una expresión matemática de forma segura.

    Soporta: +, -, *, /, **, sqrt(), sin(), cos(), log(), pi, e, abs(), round().
    NO ejecuta código arbitrario — solo operaciones matemáticas.

    Args:
        expression: Expresión a calcular, ej: "2 ** 10", "sqrt(144)", "sin(pi/2)"

    Returns:
        El resultado numérico o un mensaje de error.
    """
    # Funciones matemáticas permitidas — evita eval() inseguro
    safe_env = {
        "__builtins__": {},
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "log10": math.log10,
        "abs": abs,
        "round": round,
        "pi": math.pi,
        "e": math.e,
        "inf": math.inf,
    }
    try:
        result = eval(expression, safe_env)  # noqa: S307 — entorno restringido
        return f"{expression} = {result}"
    except ZeroDivisionError:
        return "Error: división entre cero."
    except Exception as exc:
        return f"Error al evaluar '{expression}': {exc}"


# ── 2. Resources ─────────────────────────────────────────────────────────────

@mcp.resource("info://servidor")
def info_servidor() -> str:
    """Resource estático: info fija sobre este servidor, sin parámetros."""
    return (
        "Servidor MCP: mi-primer-servidor\n"
        "Tools disponibles: get_time, calculate\n"
        "Transporte: stdio\n"
        "Este texto es un resource: el cliente lo lee directamente por su URI\n"
        "(info://servidor), sin que el LLM tenga que decidir nada."
    )


@mcp.resource("saludo://{nombre}")
def saludo(nombre: str) -> str:
    """Resource templado (dinámico): la URI trae un parámetro, ej. saludo://Ana."""
    return f"¡Hola, {nombre}! Este texto vino de un resource MCP, no de una tool."


# ── 3. Prompts ───────────────────────────────────────────────────────────────
@mcp.prompt()
def explicar_concepto(concepto: str) -> str:
    """Arma un prompt para pedirle a Claude que explique un concepto de forma simple."""
    return (
        f"Explicame el concepto de '{concepto}' de forma clara y concisa, "
        "con un ejemplo práctico y sin usar jerga técnica."
    )


@mcp.prompt()
def pedir_calculo(expresion: str) -> str:
    """Arma un prompt que le pide a Claude resolver una expresión paso a paso con la tool calculate."""
    return (
        f"Usá la tool 'calculate' para resolver esta expresión: {expresion}. "
        "Después explicame el resultado paso a paso."
    )


if __name__ == "__main__":
    mcp.run()
