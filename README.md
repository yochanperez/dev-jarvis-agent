# Dev J.A.R.V.I.S. — Orquestador de Agentes con Function Calling

Orquestador inteligente construido con **Python (FastAPI)**, **Google GenAI SDK (Function Calling)** y **React + TypeScript**. Inspirado en arquitecturas de planificación de tareas como *HuggingGPT / JARVIS*, el modelo interpreta peticiones en lenguaje natural, selecciona dinámicamente una o varias herramientas técnicas, ejecuta las comprobaciones y sintetiza una respuesta con trazabilidad completa.

## Herramientas Integradas (Tools)

- `check_website_health(url)`: Verifica disponibilidad HTTP, latencia en milisegundos y días restantes del certificado TLS/SSL.
- `inspect_github_profile(username)`: Consulta repositorios públicos recientes y lenguajes activos mediante la API de GitHub.
- `check_tcp_port(host, port)`: Evalúa conectividad y latencia sobre puertos TCP específicos.
- `get_host_environment()`: Inspecciona arquitectura, sistema operativo y versión de runtime del servidor.

## Ejecución en Local

### 1. Backend (FastAPI + Google GenAI)
```bash
cd backend
cp .env.example .env
# Opcional: agrega tu GEMINI_API_KEY de Google AI Studio en .env (sin llave funciona en modo local-fallback)

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
PYTHONPATH=. .venv/bin/python -m pytest -v
.venv/bin/python -m uvicorn app.main:app --reload --port 8002
```

### 2. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```

Abre `http://localhost:5174` para interactuar con la consola del agente.
