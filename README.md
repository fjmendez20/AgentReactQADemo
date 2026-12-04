# Agente QA — Generación de Test Plans desde Historias de Usuario

Monorepo con un agente **LangGraph + Google Gemini** que recibe una Historia de
Usuario (HU) y genera un **Test Plan en Markdown**, junto con una interfaz web
de chat en **Next.js** para usarlo.

```
Agent_QA/
├── agente-QA-react/   # Backend: agente LangGraph + API FastAPI
└── agent-chat-ui/     # Frontend: interfaz de chat (Next.js)
```

---

## Arquitectura

- **`agente-QA-react`** expone una API **FastAPI** compatible con las rutas que
  espera Agent Chat UI (hilos, historial y streaming SSE). No hace falta
  desplegar un servidor LangGraph aparte.
- **`agent-chat-ui`** es la interfaz de chat. Se conecta al backend por HTTP
  (`NEXT_PUBLIC_API_URL`), no directamente a un servidor LangGraph.

El agente incluye dos herramientas:

| Herramienta | Descripción |
| --- | --- |
| `generate_test_plan_from_hu` | Genera el Test Plan en Markdown a partir de una HU pegada como texto o adjunta como `.md`/`.txt`. |
| `search_internet` | Busca en internet con **Tavily** y devuelve como máximo 3 resultados. |

---

## Requisitos

- **Python >= 3.13** y [uv](https://docs.astral.sh/uv/)
- **Node.js 22.x** y [pnpm 10.5.1](https://pnpm.io/) (gestionado con Corepack)
- Una **API key de Google Gemini**
- Una **API key de Tavily** (opcional, solo para `search_internet`)

---

## 1. Backend (`agente-QA-react`)

```bash
cd agente-QA-react

# Instala dependencias y crea el entorno virtual
uv sync

# Crea tu archivo de variables de entorno
cp .env.example .env
```

Edita `.env` y completa al menos:

```dotenv
SIMPLE_AGENT_MODEL=gemini-3.5-flash-lite
GEMINI_API_KEY=tu_api_key_de_gemini
TAVILY_API_KEY=tu_api_key_de_tavily
SIMPLE_AGENT_MAX_TOKENS=8192
```

> `SIMPLE_AGENT_MODEL` y `SIMPLE_AGENT_MAX_TOKENS` son **obligatorios** (el código
> los lee sin valor por defecto). `TAVILY_API_KEY` puede quedar vacío: solo se
> desactiva la búsqueda en internet.

Arranca la API:

```bash
uv run python -m simple_agent
```

- Documentación interactiva: <http://127.0.0.1:8000/docs>
- Comprobación de estado: <http://127.0.0.1:8000/health>

```json
{"status":"ok","provider":"gemini","model":"gemini-3.5-flash-lite","api_key_configured":true}
```

---

## 2. Frontend (`agent-chat-ui`)

En otra terminal:

```bash
cd agent-chat-ui

# Activa pnpm con la versión fijada en package.json
corepack enable
corepack pnpm install

# Crea tu configuración local a partir del ejemplo
cp .env.example .env.local
```

`agent-chat-ui/.env.local` debe apuntar al backend local:

```dotenv
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
NEXT_PUBLIC_ASSISTANT_ID=agent
NEXT_PUBLIC_AUTH_SCHEME=
```

Arranca la UI:

```bash
corepack pnpm dev
```

Abre <http://localhost:3000>, adjunta una HU (`.md`/`.txt`) o pégala como texto y
pide, por ejemplo: **«Genera el test plan de esta HU»**.

Cuando el Test Plan aparezca en el chat, la UI permite **copiar el Markdown** o
**descargarlo como `.md`**.

---

## Flujo de uso

1. Arranca el backend en el puerto `8000` (`uv run python -m simple_agent`).
2. Arranca el frontend en el puerto `3000` (`corepack pnpm dev`).
3. En la UI, adjunta o pega la HU y solicita el Test Plan.
4. El agente valida que el contenido parezca una HU y devuelve Markdown con los
   identificadores `CA-XX`, `F-XX`, `R-XX` y `CP-XXX`.

---

## Variables de entorno del backend

| Variable | Ejemplo / defecto | Uso |
| --- | --- | --- |
| `SIMPLE_AGENT_MODEL` | `gemini-3.5-flash-lite` | Modelo de Gemini (obligatorio). |
| `GEMINI_API_KEY` | *(vacío)* | API key de Google Gemini. |
| `GOOGLE_API_KEY` | *(vacío)* | Alias alternativo de la API key de Gemini. |
| `TAVILY_API_KEY` | *(vacío)* | API key de Tavily para la búsqueda. |
| `SIMPLE_AGENT_MAX_TOKENS` | `8192` | Máximo de tokens de salida (obligatorio). |
| `API_HOST` | `127.0.0.1` | Host de FastAPI. |
| `API_PORT` | `8000` | Puerto de FastAPI. |
| `API_RELOAD` | `0` | `1` activa el auto-reload de Uvicorn. |

---

## Seguridad: qué NO se sube al repositorio

El `.gitignore` raíz excluye secretos y artefactos generados:

- `.env`, `.env.local` y cualquier `.env.*` real (solo se versionan los
  `.env.example`).
- Entornos virtuales (`.venv/`), `node_modules/`, `.next/`, `__pycache__/`,
  `.ruff_cache/`, `.mypy_cache/`, `.langgraph_api/` y logs.

Nunca subas tus claves reales. Si una clave se expuso, **rótala** y genera una
nueva en el proveedor correspondiente.

---

## Versiones

- Backend: `qa-test-plan-agent` v0.1.0 — Python >= 3.13
- Frontend: Agent Chat UI (customizado) — Next.js 16 + React 19
