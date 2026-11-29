import platform
import socket
import ssl
import time
from datetime import datetime, timezone
from urllib.parse import urlparse
import httpx

def check_website_health(url: str) -> dict:
    """Verifica disponibilidad HTTP, latencia en ms y días restantes del certificado SSL de una URL."""
    target = url if url.startswith(("http://", "https://")) else f"https://{url}"
    parsed = urlparse(target)
    hostname = parsed.hostname or ""
    ssl_days: int | None = None

    if parsed.scheme == "https" and hostname:
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((hostname, 443), timeout=4.0) as sock:
                with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    if cert and cert.get("notAfter"):
                        expiry = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                        ssl_days = (expiry - datetime.now(timezone.utc)).days
        except Exception:
            ssl_days = None

    start = time.perf_counter()
    try:
        with httpx.Client(timeout=6.0, follow_redirects=True) as client:
            res = client.get(target)
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            "url": target,
            "is_up": res.status_code < 400,
            "status_code": res.status_code,
            "latency_ms": latency_ms,
            "ssl_days_remaining": ssl_days,
        }
    except Exception as exc:
        return {
            "url": target,
            "is_up": False,
            "status_code": None,
            "latency_ms": round((time.perf_counter() - start) * 1000, 2),
            "ssl_days_remaining": ssl_days,
            "error": str(exc),
        }

def inspect_github_profile(username: str = "yochanperez") -> dict:
    """Consulta repositorios públicos recientes y estadísticas básicas de un usuario en GitHub."""
    api_url = f"https://api.github.com/users/{username}/repos?sort=updated&per_page=6"
    try:
        with httpx.Client(timeout=6.0, headers={"Accept": "application/vnd.github+json"}) as client:
            res = client.get(api_url)
            res.raise_for_status()
            repos = res.json()
        summary = [
            {
                "name": r.get("name"),
                "language": r.get("language"),
                "description": r.get("description"),
                "url": r.get("html_url"),
            }
            for r in repos
        ]
        return {"username": username, "recent_repos_count": len(summary), "repos": summary}
    except Exception as exc:
        return {"username": username, "error": str(exc)}

def check_tcp_port(host: str, port: int) -> dict:
    """Comprueba si un puerto TCP específico está abierto o cerrado en un host."""
    start = time.perf_counter()
    try:
        with socket.create_connection((host, int(port)), timeout=1.5):
            return {
                "host": host,
                "port": int(port),
                "open": True,
                "latency_ms": round((time.perf_counter() - start) * 1000, 2),
            }
    except Exception:
        return {
            "host": host,
            "port": int(port),
            "open": False,
            "latency_ms": round((time.perf_counter() - start) * 1000, 2),
        }

def get_host_environment() -> dict:
    """Obtiene información del sistema operativo, arquitectura y versión de Python del servidor."""
    return {
        "os": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
        "hostname": socket.gethostname(),
    }

AVAILABLE_TOOLS = [
    check_website_health,
    inspect_github_profile,
    check_tcp_port,
    get_host_environment,
]

TOOL_REGISTRY = {fn.__name__: fn for fn in AVAILABLE_TOOLS}
