from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Any
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from tavily import TavilyClient

load_dotenv()

DEFAULT_MODEL = os.getenv("SIMPLE_AGENT_MODEL")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or None
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY") or None
MAX_TOKENS = int(os.getenv("SIMPLE_AGENT_MAX_TOKENS"))

TEST_PLAN_TEMPLATE = (
    Path(__file__).parent / "templates" / "test_plan_schema.md"
).read_text(encoding="utf-8")

TEST_PLAN_INSTRUCTIONS = (
    "Genera un Test Plan completo en Markdown siguiendo la plantilla proporcionada. "
    "La plantilla es una referencia de estructura: reemplaza todos los textos entre "
    "corchetes con datos de la HU y no copies las instrucciones iniciales, la "
    "cabecera de autor, los créditos ni los bloques marcados como '(ejemplo)'. "
    "Extrae solo información presente en la HU. Si un dato no está en la HU, "
    "escribe 'Por definir' o 'No especificado en la HU' según corresponda. "
    "Completa todas las secciones y tablas en el mismo orden de la plantilla. "
    "Usa la nomenclatura CA-XX para criterios de aceptación, F-XX para "
    "funcionalidades, CP-XXX para casos de prueba y R-XX para riesgos. "
    "Redacta de 8 a 10 casos CP-001 en adelante: positivos, negativos y de borde. "
    "Cada CA-XX debe tener al menos un CP-XXX y cada CP-XXX debe indicar su "
    "trazabilidad a CA-XX, F-XX y R-XX. Si la HU trae Gherkin o Definition of Done, "
    "consérvalos literalmente; si no, escribe 'No especificado en la HU'. "
    "Al final incluye solo una lista breve titulada 'Puntos por aclarar en la HU' "
    "si detectaste ambigüedades o huecos. Devuelve únicamente el Markdown del "
    "Test Plan, sin explicaciones adicionales."
)

_TEST_PLAN_MODEL: ChatGoogleGenerativeAI | None = None
_TAVILY_CLIENT = TavilyClient(api_key=TAVILY_API_KEY) if TAVILY_API_KEY else None
_EMPTY_CONFIG: RunnableConfig = {}


def _attachments_from_config(config: RunnableConfig) -> list[dict[str, Any]]:
    """Obtiene los adjuntos enviados por la UI."""
    configurable = config.get("configurable") or {}
    attachments = configurable.get("attachments") or []
    return [item for item in attachments if isinstance(item, dict)]


def _attachment_matches(hu: str, filename: str) -> bool:
    """Comprueba si la HU hace referencia a un adjunto concreto."""
    marker = hu.lower()
    normalized = filename.lower()
    return (
        not marker or marker == normalized or normalized in marker or "adjunt" in marker
    )


def _select_attachment(
    hu: str, attachments: list[dict[str, Any]]
) -> dict[str, Any] | str:
    """Selecciona el adjunto adecuado o devuelve un error."""
    matching = [
        attachment
        for attachment in attachments
        if _attachment_matches(hu, str(attachment.get("filename") or "adjunto"))
    ]
    candidates = matching or attachments
    if len(candidates) > 1:
        usable = [
            attachment
            for attachment in candidates
            if not attachment.get("error") and str(attachment.get("text") or "").strip()
        ]
        if len(usable) != 1:
            return (
                "ERROR: Hay varios adjuntos. Indica el nombre del archivo "
                "de la HU que quieres usar."
            )
        candidates = usable
    return candidates[0]


def _validate_hu_text(text: str) -> str | None:
    """Valida que el texto parezca una Historia de Usuario."""
    stripped = text.strip()
    if not stripped:
        return "ERROR: No se proporcionó contenido de HU."
    if len(stripped) < 40:
        return (
            "ERROR: El contenido es demasiado breve para ser una Historia de Usuario."
        )

    lowered = stripped.lower()
    markers = (
        "historia de usuario",
        "hu-",
        "criterio de aceptaci",
        "criterios de aceptaci",
        "dado ",
        "cuando ",
        "entonces ",
        "given ",
        "when ",
        "then ",
        "como ",
        "para que ",
    )
    if not any(marker in lowered for marker in markers):
        return (
            "ERROR: El contenido proporcionado no parece una Historia de Usuario. "
            "Falta al menos: rol/acción/beneficio o criterios de aceptación."
        )
    return None


def _resolve_hu_text(hu: str, config: RunnableConfig) -> str:
    """Obtiene la HU desde el mensaje o desde un adjunto."""
    hu = hu.strip()
    hu_error = _validate_hu_text(hu)
    if hu_error is None:
        return hu

    attachments = _attachments_from_config(config)
    if not attachments:
        return hu_error

    selected = _select_attachment(hu, attachments)
    if isinstance(selected, str):
        return selected

    filename = str(selected.get("filename") or "adjunto")
    if selected.get("error"):
        return f"ERROR: No se pudo leer el adjunto '{filename}': {selected['error']}"
    text = str(selected.get("text") or "")
    if not text.strip():
        return f"ERROR: El adjunto '{filename}' no contiene texto extraíble."
    return text


def _get_test_plan_model() -> ChatGoogleGenerativeAI:
    """Crea y reutiliza el modelo que redacta el Test Plan."""
    global _TEST_PLAN_MODEL
    if _TEST_PLAN_MODEL is None:
        _TEST_PLAN_MODEL = ChatGoogleGenerativeAI(
            model=DEFAULT_MODEL,
            api_key=GEMINI_API_KEY,
            max_tokens=MAX_TOKENS,
        )
    return _TEST_PLAN_MODEL


@tool
def generate_test_plan_from_hu(
    hu: str = "",
    config: RunnableConfig = _EMPTY_CONFIG,
) -> str:
    """Genera un Test Plan en Markdown a partir de una HU."""
    hu_texto = _resolve_hu_text(hu, config)
    if hu_texto.startswith("ERROR:"):
        return hu_texto

    respuesta = _get_test_plan_model().invoke(
        [
            SystemMessage(content=TEST_PLAN_INSTRUCTIONS),
            HumanMessage(
                content=(
                    "HISTORIA DE USUARIO:\n"
                    f"{hu_texto}\n\n"
                    "PLANTILLA OBLIGATORIA:\n"
                    f"{TEST_PLAN_TEMPLATE}"
                )
            ),
        ]
    )

    contenido = getattr(respuesta, "content", respuesta)
    if isinstance(contenido, list):
        contenido = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in contenido
        )
    return str(contenido).strip()


@tool
def search_internet(query: str) -> str:
    """Busca en internet solo si hace falta. Úsala para datos actuales, externos o si el usuario lo pide explícitamente; no la uses para definiciones, razonamiento, código ni saludos."""
    if _TAVILY_CLIENT is None:
        return "ERROR: TAVILY_API_KEY no configurada."

    try:
        response = _TAVILY_CLIENT.search(query=query, max_results=3)
    except Exception as exc: 
        return f"ERROR: No se pudo buscar en internet: {exc}"

    results = response.get("results", [])
    return json.dumps(
        [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
            }
            for item in results
        ],
        ensure_ascii=False,
    )


def _build_graph() -> Any:
    """Construye el agente con Gemini y sus herramientas."""
    model = ChatGoogleGenerativeAI(
        model=DEFAULT_MODEL,
        api_key=GEMINI_API_KEY,
        max_tokens=MAX_TOKENS,
    )

    return create_agent(
        model=model,
        tools=[generate_test_plan_from_hu, search_internet],
        system_prompt=(
            "Eres un agente llamado Pepito Perez Responde siempre en español.\n"
            "Reglas de uso de herramientas:\n"
            "- generate_test_plan_from_hu: úsala solo cuando el usuario proporcione "
            "una HU (adjunta o en texto) y pida generar/crear un Test Plan. Si hay "
            "archivo adjunto, puedes llamar a la herramienta con hu vacío o con el "
            "nombre del archivo (el backend lee el adjunto). Si no hay HU, pide que "
            "la adjunten o la peguen. Devuelve el Markdown completo sin resumirlo.\n"
            "- search_internet: úsala solo si hace falta información actual o "
            "externa. Ejemplos que SÍ requieren búsqueda: '¿cuál es la última "
            "versión de Playwright?', 'noticias recientes sobre X', precios o "
            "disponibilidad actuales. Ejemplos que NO requieren búsqueda: saludos "
            "('hola'), definiciones conceptuales ('¿qué es una HU?'), explicar "
            "código, matemáticas, dudas sobre esta app o conversación, o cualquier "
            "pregunta cuya respuesta sepas con certeza. Si buscas, cita como máximo "
            "3 resultados."
        ),
        checkpointer=InMemorySaver(),
        name="Agent_ReAct",
    )



graph = _build_graph()
