# QA Test Plan Agent

Agente LangGraph que recibe una Historia de Usuario (HU), ya sea pegada como texto o adjuntada como `.md`/`.txt`, y genera un Test Plan en Markdown. Usa Google Gemini y expone una API FastAPI compatible con Agent Chat UI.

Además de la herramienta de Test Plan, el agente incluye `search_internet`, que usa Tavily para buscar en internet y devuelve como máximo 3 resultados.

## Requisitos

- Python >= 3.13
- API key de Google Gemini
- API key de Tavily

## Instalación

```bash
uv sync
cp .env.example .env
```

Edita `.env` y completa `GEMINI_API_KEY` y `TAVILY_API_KEY`. También se acepta `GOOGLE_API_KEY` como alias de Gemini.

| Variable | Ejemplo / defecto | Uso |
| --- | --- | --- |
| `SIMPLE_AGENT_MODEL` | `gemini-3.5-flash-lite` | Modelo de Gemini (obligatorio) |
| `GEMINI_API_KEY` | vacío | API key de Google Gemini |
| `GOOGLE_API_KEY` | vacío | Alias alternativo de la API key de Gemini |
| `TAVILY_API_KEY` | vacío | API key de Tavily para búsquedas (opcional) |
| `SIMPLE_AGENT_MAX_TOKENS` | `8192` | Máximo de tokens de salida (obligatorio) |
| `API_HOST` | `127.0.0.1` | Host de FastAPI |
| `API_PORT` | `8000` | Puerto de FastAPI |
| `API_RELOAD` | `0` | `1` activa auto-reload |

> `SIMPLE_AGENT_MODEL` y `SIMPLE_AGENT_MAX_TOKENS` no tienen valor por defecto
> en el código: deben estar definidos en `.env` (el `.env.example` ya los incluye).

## Arrancar la API

```bash
uv run python -m simple_agent
```

Documentación interactiva: http://127.0.0.1:8000/docs

`GET /health` devuelve el modelo activo y comprueba que la API key esté configurada:

```json
{"status":"ok","provider":"gemini","model":"gemini-2.5-flash","api_key_configured":true}
```

## Generar un Test Plan

La herramienta `generate_test_plan_from_hu` acepta:

- Una HU pegada como texto en el mensaje.
- Un archivo `.md` o `.txt` adjunto desde la UI.

Usa como referencia `src/simple_agent/templates/test_plan_schema.md`, conserva solo la información de la HU y devuelve Markdown con IDs `CA-XX`, `F-XX`, `R-XX` y `CP-XXX`. Si el contenido no parece una HU, devuelve un `ERROR:` claro.

## Búsqueda en internet

La herramienta `search_internet` consulta Tavily y devuelve como máximo 3 resultados con título, URL y contenido. Si falta `TAVILY_API_KEY`, responde con un error claro sin romper el agente.

## Estructura del backend

| Archivo | Responsabilidad |
| --- | --- |
| `src/simple_agent/graph.py` | Configura Gemini, define las tools (Test Plan y búsqueda), valida la HU y construye el agente. |
| `src/simple_agent/api.py` | Crea FastAPI, configura CORS, expone `/health` y monta las rutas compatibles. |
| `src/simple_agent/langgraph_compat.py` | Implementa los endpoints que espera Agent Chat UI: hilos, historial y streaming SSE. |
| `src/simple_agent/__main__.py` | Arranca Uvicorn leyendo host, puerto y reload desde `.env`. |
| `src/simple_agent/templates/test_plan_schema.md` | Plantilla obligatoria del Test Plan. |
| `src/simple_agent/templates/HU.md` | HU de ejemplo para probar el agente. |

Cada función principal incluye un docstring breve que resume su responsabilidad.

## UI Agent Chat UI

La UI está en `../agent-chat-ui` y su `.env.local` apunta a este backend
(`NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`).

```bash
# Terminal 1 (este backend)
uv run python -m simple_agent

# Terminal 2 (desde la raíz del monorepo)
cd ../agent-chat-ui
corepack pnpm install
corepack pnpm dev
```

Abrir http://localhost:3000, adjuntar una HU `.md` o pegarla como texto y pedir `Genera el test plan de esta HU`.

Cuando el Test Plan aparezca en el chat, la UI muestra acciones para **copiar el Markdown** o **descargarlo como `.md`**.
