import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from .schemas import ChatResponse, ToolTrace
from .tools import AVAILABLE_TOOLS, TOOL_REGISTRY

load_dotenv()

SYSTEM_PROMPT = (
    "Eres J.A.R.V.I.S., un asistente técnico de ingeniería de software, DevOps y QA. "
    "Cuando el usuario pida revisar sitios web, puertos, repositorios de GitHub o el entorno del servidor, "
    "usa las herramientas disponibles antes de responder. Responde en español de forma clara, técnica y directa."
)

def _run_offline_fallback(prompt: str, model_name: str) -> ChatResponse:
    """Permite probar el flujo de herramientas en local antes de configurar GEMINI_API_KEY."""
    lower = prompt.lower()
    traces: list[ToolTrace] = []

    if "github" in lower or "repo" in lower:
        args = {"username": "yochanperez"}
        res = TOOL_REGISTRY["inspect_github_profile"](**args)
        traces.append(ToolTrace(tool_name="inspect_github_profile", arguments=args, result=res))
    if "yozens" in lower or "pixel" in lower or "http" in lower or "ssl" in lower or "web" in lower:
        target = "https://yozens.shop" if "yozens" in lower else "https://pixeltech.uaeftt-ute.site"
        args = {"url": target}
        res = TOOL_REGISTRY["check_website_health"](**args)
        traces.append(ToolTrace(tool_name="check_website_health", arguments=args, result=res))
    if "puerto" in lower or "port" in lower or "ssh" in lower:
        args = {"host": "127.0.0.1", "port": 22}
        res = TOOL_REGISTRY["check_tcp_port"](**args)
        traces.append(ToolTrace(tool_name="check_tcp_port", arguments=args, result=res))
    if not traces:
        res = TOOL_REGISTRY["get_host_environment"]()
        traces.append(ToolTrace(tool_name="get_host_environment", arguments={}, result=res))

    reply = (
        "Modo local activo (configura GEMINI_API_KEY en backend/.env para razonamiento completo con Gemini). "
        f"Se ejecutaron {len(traces)} herramienta(s) sobre tu instrucción y los resultados están en el panel de trazas."
    )
    return ChatResponse(reply=reply, model=model_name, mode="local-fallback", traces=traces)

def run_jarvis_agent(prompt: str) -> ChatResponse:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

    if not api_key or api_key == "tu_api_key_de_google_ai_studio":
        return _run_offline_fallback(prompt, model_name)

    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=AVAILABLE_TOOLS,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.2,
    )

    contents: list[types.Content] = [
        types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
    ]
    traces: list[ToolTrace] = []

    for _ in range(5):
        response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=config,
        )

        if not response.function_calls:
            return ChatResponse(
                reply=response.text or "Tarea completada sin salida textual.",
                model=model_name,
                mode="gemini-function-calling",
                traces=traces,
            )

        model_content = response.candidates[0].content
        contents.append(model_content)

        tool_parts: list[types.Part] = []
        for fc in response.function_calls:
            fn_name = fc.name
            fn_args = dict(fc.args) if fc.args else {}
            fn = TOOL_REGISTRY.get(fn_name)
            output = fn(**fn_args) if fn else {"error": f"Herramienta desconocida: {fn_name}"}
            traces.append(ToolTrace(tool_name=fn_name, arguments=fn_args, result=output))
            tool_parts.append(
                types.Part.from_function_response(
                    name=fn_name,
                    response={"result": output},
                )
            )

        contents.append(types.Content(role="tool", parts=tool_parts))

    return ChatResponse(
        reply="Se alcanzó el límite máximo de iteraciones de herramientas.",
        model=model_name,
        mode="gemini-function-calling",
        traces=traces,
    )
