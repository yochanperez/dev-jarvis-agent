import socket
from fastapi.testclient import TestClient
from app.main import app
from app.tools import check_tcp_port, get_host_environment

client = TestClient(app)

def test_health_and_tools_catalog():
    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    assert health_res.json() == {"status": "ok"}

    tools_res = client.get("/api/tools")
    assert tools_res.status_code == 200
    names = [t["name"] for t in tools_res.json()]
    assert "check_website_health" in names
    assert "inspect_github_profile" in names

def test_tcp_port_and_environment_tools():
    env = get_host_environment()
    assert "python_version" in env

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    try:
        res = check_tcp_port("127.0.0.1", port)
        assert res["open"] is True
    finally:
        srv.close()

def test_chat_endpoint_fallback_mode(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    res = client.post("/api/chat", json={"prompt": "Revisa el puerto 22 y el entorno del servidor"})
    assert res.status_code == 200
    body = res.json()
    assert body["mode"] == "local-fallback"
    assert len(body["traces"]) >= 1
