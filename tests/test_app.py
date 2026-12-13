import app as app_module
from validators import validate_ip, validate_ports

def test_localhost_is_valid():
    "Verifica se o endereço local é aceito"
    assert validate_ip("127.0.0.1") == "127.0.0.1"

def test_public_ip_is_blocked():
    "Verifica se os endereços públicos são bloqueados"
    import pytest
    with pytest.raises(ValueError):
        validate_ip("8.8.8.8")

def test_valid_port_range():
    "Verifica se um intervalo válido é aceito"
    start, end = validate_ports(80, 100)
    assert start == 80
    assert end == 100

def test_invalid_port_range():
    """Verifica se um intervalo invertido é rejeitado."""
    import pytest
    with pytest.raises(ValueError):
        validate_ports(100, 80)

def test_scan_endpoint(monkeypatch):
    "Testa a API sem precisar realizar uma conexão real"
    fake_report = { #substitui temporariamente o scanner real por um resultado de teste
        "address": "127.0.0.1",
        "start_port": 8000,
        "end_port": 8000,
        "duration_seconds": 0.01,
        "results": [
            {
                "port": 8000,
                "status": "open",
                "service": "http-alt",
                "banner": None
            }
        ],
        "summary": {
            "total": 1,
            "open": 1,
            "closed": 0,
            "no_response": 0
        }
    }
    monkeypatch.setattr(app_module, "scan_ports", lambda *args: fake_report)
    monkeypatch.setattr(app_module, "save_history", lambda report: [report])
    client = app_module.app.test_client()
    response = client.post(
        "/api/scan",
        json={
            "address": "127.0.0.1",
            "start_port": 8000,
            "end_port": 8000
        }
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["summary"]["open"] == 1

def test_security_headers():
    "Verifica se os cabeçalhos de segurança estão presentes"
    client = app_module.app.test_client()
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in response.headers