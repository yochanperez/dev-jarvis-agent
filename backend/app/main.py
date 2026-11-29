from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .orchestrator import run_jarvis_agent
from .schemas import ChatRequest, ChatResponse
from .tools import AVAILABLE_TOOLS

app = FastAPI(title="Dev Jarvis Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/tools")
def list_tools():
    return [
        {"name": fn.__name__, "description": (fn.__doc__ or "").strip()}
        for fn in AVAILABLE_TOOLS
    ]

@app.post("/api/chat", response_model=ChatResponse)
def chat_with_jarvis(payload: ChatRequest):
    return run_jarvis_agent(payload.prompt)
