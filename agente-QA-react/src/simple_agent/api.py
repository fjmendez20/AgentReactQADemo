"""Punto de entrada FastAPI del agente QA.

Este módulo solo se encarga de:
1. Crear la aplicación HTTP.
2. Permitir las peticiones de la UI local mediante CORS.
3. Exponer ``/health``.
4. Registrar las rutas compatibles con LangGraph que usa Agent Chat UI.
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from simple_agent.graph import DEFAULT_MODEL, GEMINI_API_KEY
from simple_agent.langgraph_compat import router as langgraph_router

# Aplicación principal. ``title`` y ``version`` aparecen en /docs.
app = FastAPI(title="Agent ReAct", version="0.1.0")

# La UI corre en otro puerto (3000), por eso el navegador necesita CORS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas que imitan la API de LangGraph para que Agent Chat UI funcione sin
# desplegar un servidor LangGraph independiente.
app.include_router(langgraph_router)


@app.get("/health")
async def health() -> dict[str, Any]:
    """Comprueba que el servidor arrancó y que existe una API key de Gemini.

    Devuelve 503 si falta la clave para que el síntoma sea evidente antes de
    enviar una HU y recibir un error del proveedor.
    """
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY no configurada",
        )

    return {
        "status": "ok",
        "provider": "gemini",
        "model": DEFAULT_MODEL,
        "api_key_configured": True,
    }
