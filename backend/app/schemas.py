from typing import Any, Optional
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=2, description="Instrucción para el agente Jarvis")

class ToolTrace(BaseModel):
    tool_name: str
    arguments: dict[str, Any]
    result: dict[str, Any]

class ChatResponse(BaseModel):
    reply: str
    model: str
    mode: str
    traces: list[ToolTrace]
