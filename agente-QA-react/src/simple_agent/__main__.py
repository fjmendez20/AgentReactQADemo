"""Arranca el backend FastAPI con Uvicorn."""

import os

import uvicorn
from dotenv import load_dotenv

# Carga .env antes de leer API_HOST, API_PORT y API_RELOAD.
load_dotenv()

if __name__ == "__main__":
    uvicorn.run(
        # Ruta de importación de la aplicación FastAPI.
        "simple_agent.api:app",
        host=os.getenv("API_HOST", "127.0.0.1"),
        port=int(os.getenv("API_PORT", "8000")),
        # Con reload=1, Uvicorn reinicia el servidor al guardar cambios.
        reload=os.getenv("API_RELOAD", "0") == "1",
    )
