"""Capa de compatibilidad con la API que espera Agent Chat UI.

Agent Chat UI usa el SDK de LangGraph. En lugar de desplegar un servidor
LangGraph completo, este módulo implementa en memoria los endpoints mínimos:

- ``GET /info``: anuncia el grafo disponible.
- ``POST /threads`` y ``POST /threads/search``: crean y listan conversaciones.
- ``POST /threads/{id}/history`` y ``GET /threads/{id}/state``: recuperan
  mensajes para el historial de la UI.
- ``POST /threads/{id}/runs/stream``: ejecuta el agente y devuelve eventos SSE.

El estado se guarda en memoria: al reiniciar el backend se pierden los hilos.
"""

from __future__ import annotations

import base64
import binascii
import json
import uuid
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from google.genai.errors import APIError
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError

from simple_agent.graph import DEFAULT_MODEL, graph

# Identificador que debe coincidir con NEXT_PUBLIC_ASSISTANT_ID en la UI.
ASSISTANT_ID = "agent"

# Únicos adjuntos que el backend decodifica como HU de texto.
TEXT_MIME_TYPES = {"text/plain", "text/markdown"}

# LangChain usa nombres como "AIMessage"; la API de LangGraph usa "ai".
_TYPE_ALIASES = {
    "AIMessage": "ai",
    "AIMessageChunk": "ai",
    "HumanMessage": "human",
    "HumanMessageChunk": "human",
    "SystemMessage": "system",
    "SystemMessageChunk": "system",
    "ToolMessage": "tool",
    "ToolMessageChunk": "tool",
}


@dataclass
class ThreadStateRecord:
    """Una versión del estado de un hilo (similar a un checkpoint)."""

    values: dict[str, Any]
    checkpoint_id: str
    parent_checkpoint_id: str | None
    created_at: str


@dataclass
class ThreadRecord:
    """Un hilo de conversación con todas sus versiones de estado."""

    thread_id: str
    metadata: dict[str, Any]
    created_at: str
    states: list[ThreadStateRecord] = field(default_factory=list)

    @property
    def values(self) -> dict[str, Any]:
        """Devuelve el estado más reciente o un estado vacío."""
        return self.states[-1].values if self.states else {"messages": []}


# Almacén en memoria. Es suficiente para la demo, pero no persiste al reiniciar.
_THREADS: dict[str, ThreadRecord] = {}

# Router que api.py monta dentro de la aplicación FastAPI.
router = APIRouter()


def _now() -> str:
    """Devuelve la fecha actual en ISO 8601 con zona UTC."""
    return datetime.now(tz=UTC).isoformat()


def _content_blocks(content: Any) -> list[dict[str, Any]]:
    """Normaliza el contenido multimodal a una lista de bloques con tipo."""
    if isinstance(content, list):
        return [block for block in content if isinstance(block, dict)]
    return []


def _attachment_from_block(block: dict[str, Any]) -> dict[str, Any] | None:
    """Convierte un bloque ``file`` de la UI en un adjunto de texto.

    Solo se aceptan ``text/plain`` y ``text/markdown``. El contenido llega en
    base64, se decodifica a UTF-8 y se guarda junto al nombre del archivo.
    """
    if block.get("type") != "file":
        return None

    mime_type = str(block.get("mimeType") or "")
    if mime_type not in TEXT_MIME_TYPES:
        return None

    data = block.get("data")
    if not isinstance(data, str) or not data:
        return None

    metadata = block.get("metadata")
    if not isinstance(metadata, dict):
        metadata = {}
    filename = str(metadata.get("filename") or "adjunto")

    text = ""
    error: str | None = None
    try:
        raw = base64.b64decode(data, validate=True)
        text = raw.decode("utf-8", errors="replace")
    except (binascii.Error, OSError, UnicodeDecodeError, ValueError) as exc:
        error = str(exc)

    return {
        "filename": filename,
        "mime_type": mime_type,
        "text": text,
        "error": error,
    }


def _attachments_from_content(content: Any) -> list[dict[str, Any]]:
    """Recoge todos los adjuntos de texto de un mensaje multimodal."""
    attachments: list[dict[str, Any]] = []
    for block in _content_blocks(content):
        attachment = _attachment_from_block(block)
        if attachment is not None:
            attachments.append(attachment)
    return attachments


def _text(content: Any) -> str:
    """Convierte contenido de LangChain al texto plano que muestra la UI."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(str(block.get("text", "")))
                elif block.get("type") == "file":
                    metadata = block.get("metadata")
                    if not isinstance(metadata, dict):
                        metadata = {}
                    filename = str(metadata.get("filename") or "adjunto")
                    parts.append(f"[Archivo adjunto: {filename}]")
        return "".join(parts)
    return str(content)


def _message_type(message: BaseMessage | dict[str, Any]) -> str:
    """Normaliza el tipo de mensaje al formato de la API de LangGraph."""
    if isinstance(message, dict):
        raw = str(message.get("type") or message.get("role") or "ai")
    else:
        raw = str(getattr(message, "type", "ai"))
    raw = _TYPE_ALIASES.get(raw, raw)
    return raw.lower()


def _serialize_message(
    message: BaseMessage | dict[str, Any], message_id: str | None = None
) -> dict[str, Any]:
    """Convierte un mensaje de LangChain en JSON serializable para la UI."""
    type_ = _message_type(message)
    if isinstance(message, dict):
        result: dict[str, Any] = {
            "id": message_id or str(message.get("id") or uuid.uuid4()),
            "type": type_,
            "content": _text(message.get("content")),
        }
        if type_ == "tool":
            result["tool_call_id"] = str(message.get("tool_call_id") or "")
        if type_ == "ai" and message.get("tool_calls"):
            result["tool_calls"] = message["tool_calls"]
        return result

    result = {
        "id": message_id or str(getattr(message, "id", None) or uuid.uuid4()),
        "type": type_,
        "content": _text(message.content),
    }
    if isinstance(message, AIMessage):
        calls = getattr(message, "tool_calls", []) or []
        if calls:
            result["tool_calls"] = calls
    if isinstance(message, ToolMessage):
        result["tool_call_id"] = str(message.tool_call_id)
    return result


def _to_lc_message(message: dict[str, Any]) -> BaseMessage:
    """Convierte un mensaje entrante de la UI a un mensaje de LangChain."""
    type_ = _message_type(message)
    message_id = message.get("id")
    content = message.get("content", "")
    if type_ in {"human", "user"}:
        return HumanMessage(content=_text(content), id=message_id)
    if type_ in {"ai", "assistant"}:
        return AIMessage(
            content=_text(content),
            tool_calls=message.get("tool_calls") or [],
            id=message_id,
        )
    if type_ == "tool":
        return ToolMessage(
            content=_text(content),
            tool_call_id=str(message.get("tool_call_id") or ""),
            id=message_id,
        )
    return SystemMessage(content=_text(content), id=message_id)


def _serialize_final_messages(
    messages: Any, last_ai_id: str | None = None
) -> list[dict[str, Any]]:
    """Serializa el estado final y alinea IDs de tool calls con la UI.

    La UI necesita que el mensaje AI con ``tool_calls`` y el ``ToolMessage``
    compartan el mismo identificador. Aquí se reconstruyen esas relaciones.
    """
    result: list[dict[str, Any]] = []
    used: set[str] = set()
    for message in messages or []:
        message_id = (
            message.get("id")
            if isinstance(message, dict)
            else getattr(message, "id", None)
        )
        if isinstance(message, AIMessage):
            calls = getattr(message, "tool_calls", []) or []
            if calls:
                message_id = calls[0].get("id") or message_id
            elif last_ai_id and last_ai_id not in used:
                message_id = last_ai_id
        elif isinstance(message, ToolMessage):
            tool_call_id = getattr(message, "tool_call_id", None) or message_id
            message_id = f"tool-{tool_call_id}"
        message_id = str(message_id or uuid.uuid4())
        used.add(message_id)
        result.append(_serialize_message(message, message_id))
    return result


async def _json_body(request: Request) -> dict[str, Any]:
    """Lee el cuerpo JSON y devuelve ``{}`` si está vacío o es inválido."""
    raw = await request.body()
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _get_or_create_thread(
    thread_id: str | None = None, metadata: dict[str, Any] | None = None
) -> ThreadRecord:
    """Devuelve un hilo existente o crea uno nuevo con metadatos por defecto."""
    resolved = thread_id or str(uuid.uuid4())
    if resolved not in _THREADS:
        merged = dict(metadata or {})
        merged.setdefault("graph_id", ASSISTANT_ID)
        _THREADS[resolved] = ThreadRecord(
            thread_id=resolved,
            metadata=merged,
            created_at=_now(),
        )
    return _THREADS[resolved]


def _thread_dict(record: ThreadRecord) -> dict[str, Any]:
    """Serializa un hilo para los endpoints de listado y creación."""
    return {
        "thread_id": record.thread_id,
        "metadata": record.metadata,
        "created_at": record.created_at,
        "updated_at": record.states[-1].created_at
        if record.states
        else record.created_at,
        "status": "idle",
        "values": record.values,
    }


def _state_dict(record: ThreadRecord, state: ThreadStateRecord) -> dict[str, Any]:
    """Serializa una versión concreta del estado del hilo."""
    return {
        "values": state.values,
        "next": [],
        "checkpoint": {
            "thread_id": record.thread_id,
            "checkpoint_ns": "",
            "checkpoint_id": state.checkpoint_id,
        },
        "parent_checkpoint": (
            {
                "thread_id": record.thread_id,
                "checkpoint_ns": "",
                "checkpoint_id": state.parent_checkpoint_id,
            }
            if state.parent_checkpoint_id
            else None
        ),
        "metadata": {},
        "created_at": state.created_at,
        "tasks": [],
    }


def _sse(event: str, data: Any) -> str:
    """Formatea un evento Server-Sent Events (SSE)."""
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


# ---------------------------------------------------------------------------
# Endpoints consumidos por Agent Chat UI
# ---------------------------------------------------------------------------
@router.get("/info")
async def info() -> dict[str, Any]:
    """Anuncia el grafo y el modelo activo a la UI."""
    return {
        "version": "0.1.0",
        "graphs": {ASSISTANT_ID: {"name": ASSISTANT_ID, "description": DEFAULT_MODEL}},
    }


@router.post("/threads")
async def create_thread(request: Request) -> dict[str, Any]:
    """Crea un hilo nuevo o registra uno con el ``thread_id`` indicado."""
    payload = await _json_body(request)
    record = _get_or_create_thread(
        str(payload["thread_id"]) if payload.get("thread_id") else None,
        payload.get("metadata") if isinstance(payload.get("metadata"), dict) else None,
    )
    return _thread_dict(record)


@router.post("/threads/search")
async def search_threads(request: Request) -> list[dict[str, Any]]:
    """Lista hilos, opcionalmente filtrados por grafo/asistente."""
    payload = await _json_body(request)
    metadata = payload.get("metadata") or {}
    wanted = None
    if isinstance(metadata, dict):
        wanted = metadata.get("graph_id") or metadata.get("assistant_id")
    records = [
        record
        for record in _THREADS.values()
        if wanted is None
        or record.metadata.get("graph_id") == wanted
        or record.metadata.get("assistant_id") == wanted
    ]
    records.sort(key=lambda record: record.created_at, reverse=True)
    limit = int(payload.get("limit") or len(records))
    offset = int(payload.get("offset") or 0)
    return [_thread_dict(record) for record in records[offset : offset + limit]]


@router.post("/threads/{thread_id}/history")
async def thread_history(thread_id: str, request: Request) -> list[dict[str, Any]]:
    """Devuelve las últimas versiones del estado de un hilo."""
    await _json_body(request)
    record = _get_or_create_thread(thread_id)
    limit = 10
    return [_state_dict(record, state) for state in reversed(record.states[-limit:])]


@router.get("/threads/{thread_id}/state")
async def thread_state(thread_id: str) -> dict[str, Any]:
    """Devuelve el estado actual de un hilo; vacío si todavía no tiene turnos."""
    record = _get_or_create_thread(thread_id)
    if not record.states:
        return {
            "values": {"messages": []},
            "next": [],
            "checkpoint": None,
            "parent_checkpoint": None,
            "metadata": {},
            "created_at": None,
            "tasks": [],
        }
    return _state_dict(record, record.states[-1])


@router.post("/threads/{thread_id}/runs/stream")
async def stream_run(thread_id: str, request: Request) -> StreamingResponse:
    """Ejecuta el agente y transmite eventos SSE mientras genera la respuesta.

    La UI envía los mensajes nuevos en ``input.messages``. Los adjuntos de texto
    se extraen de esos bloques y se pasan al grafo en ``configurable`` para que
    ``generate_test_plan_from_hu`` pueda leerlos.
    """
    if graph is None:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY no configurada",
        )
    payload = await _json_body(request)
    record = _get_or_create_thread(thread_id, payload.get("metadata"))
    run_id = str(uuid.uuid4())
    input_value = payload.get("input") or {}
    incoming = input_value.get("messages") if isinstance(input_value, dict) else None

    # La UI envía solo el turno nuevo, pero el estado guardado conserva el
    # historial. Se usa como base para que los turnos anteriores no se pierdan.
    existing_messages = [dict(message) for message in record.values.get("messages", [])]

    # Si hay mensajes nuevos, se convierten a LangChain y se buscan adjuntos.
    # Si no, se reutiliza el estado guardado del hilo.
    if isinstance(incoming, list) and incoming:
        incoming_dicts = [message for message in incoming if isinstance(message, dict)]
        lc_messages = [_to_lc_message(message) for message in incoming_dicts]
        live_messages: list[dict[str, Any]] = [
            *existing_messages,
            *[
                _serialize_message(message, str(message.get("id") or uuid.uuid4()))
                for message in incoming_dicts
            ],
        ]
        attachments: list[dict[str, Any]] = []
        for message in incoming_dicts:
            attachments.extend(_attachments_from_content(message.get("content")))
    else:
        lc_messages = []
        live_messages = existing_messages
        attachments = []

    final_values: dict[str, Any] | None = None
    last_ai_id: str | None = None

    async def events() -> AsyncIterator[str]:
        """Generador que traduce los chunks del grafo a eventos de la UI."""
        nonlocal final_values, last_ai_id
        yield _sse("metadata", {"run_id": run_id, "thread_id": thread_id})
        yield _sse("values", {"messages": live_messages})
        try:
            async for mode, chunk in graph.astream(
                {"messages": lc_messages},
                config={
                    "configurable": {
                        "thread_id": thread_id,
                        "attachments": attachments,
                    }
                },
                # "messages" permite mostrar texto incremental; "values" guarda
                # el estado completo final.
                stream_mode=["messages", "values"],
            ):
                if mode == "values" and isinstance(chunk, dict):
                    final_values = chunk
                    continue
                if mode != "messages":
                    continue
                message, metadata = chunk if isinstance(chunk, tuple) else (chunk, {})
                calls = list(getattr(message, "tool_calls", []) or [])

                # Los mensajes de herramienta se muestran como bloques de tool call.
                if isinstance(message, ToolMessage):
                    tool_call_id = getattr(message, "tool_call_id", None)
                    message_id = (
                        f"tool-{tool_call_id}" if tool_call_id else str(uuid.uuid4())
                    )
                    if not any(item["id"] == message_id for item in live_messages):
                        live_messages.append(_serialize_message(message, message_id))

                # Los mensajes AI pueden ser texto incremental o una llamada a tool.
                elif isinstance(message, AIMessage):
                    delta = _text(getattr(message, "content", ""))
                    if not delta and not calls:
                        continue
                    if calls:
                        message_id = str(calls[0].get("id") or uuid.uuid4())
                    else:
                        if last_ai_id is None:
                            namespace = (
                                metadata.get("langgraph_checkpoint_ns")
                                if isinstance(metadata, dict)
                                else None
                            )
                            last_ai_id = f"ai-{namespace or uuid.uuid4()}"
                        message_id = last_ai_id
                    existing = next(
                        (item for item in live_messages if item["id"] == message_id),
                        None,
                    )
                    if existing is None:
                        live_messages.append(_serialize_message(message, message_id))
                    else:
                        if delta:
                            existing["content"] = (
                                str(existing.get("content", "")) + delta
                            )
                        if calls:
                            existing["tool_calls"] = calls
                else:
                    continue
                yield _sse("values", {"messages": live_messages})

            # Guarda una versión del estado para que el historial de la UI
            # pueda reconstruir la conversación.
            values = final_values or {"messages": live_messages}

            # El estado final del grafo puede traer el último AIMessage con
            # contenido vacío aunque el texto ya se envió por "messages".
            # Conservar live_messages evita que el Test Plan desaparezca al
            # terminar el stream.
            if live_messages:
                values = {**values, "messages": live_messages}
            else:
                values = {
                    **values,
                    "messages": _serialize_final_messages(
                        values.get("messages"), last_ai_id
                    ),
                }
            parent = record.states[-1].checkpoint_id if record.states else None
            record.states.append(
                ThreadStateRecord(
                    values=values,
                    checkpoint_id=str(uuid.uuid4()),
                    parent_checkpoint_id=parent,
                    created_at=_now(),
                )
            )
            yield _sse("values", values)
        except (
            APIError,
            ChatGoogleGenerativeAIError,
            httpx.HTTPError,
            OSError,
            RuntimeError,
            ValueError,
        ) as exc:
            # La UI recibe un evento de error en vez de cerrar el stream sin datos.
            yield _sse("error", {"error": str(exc), "message": str(exc)})

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Content-Location": f"/threads/{thread_id}/runs/{run_id}",
        },
    )
