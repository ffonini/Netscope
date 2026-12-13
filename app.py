from datetime import datetime, timezone
from flask import Flask, jsonify, render_template, request
from validators import validate_ip, validate_ports
from scanner import scan_ports
from history import load_history, save_history

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 #limita o tamanho das requisições recebidas

@app.after_request
def security_headers(response):
    "Adiciona cabeçalhos básicos de segurança HTTP"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "connect-src 'self'; "
        "img-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'none'"
    )
    return response

@app.get("/")
def index():
    "Abre a interface principal"
    return render_template("index.html")

@app.post("/api/scan")
def api_scan():
    "Recebe os dados e executa uma varredura TCP"
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "error": "Requisição JSON inválida"
        }), 400
    try: #recebe e valida o endereço do ip
        address = validate_ip(str(data.get("address", "")).strip())

        start_port, end_port = validate_ports( #valida o intervalo de portas
            data.get("start_port"),
            data.get("end_port")
        )

        report = scan_ports(address, start_port, end_port) #executa o scanner
        report["scanned_at"] = datetime.now(timezone.utc).isoformat() #adiciona a data e o horário
        save_history(report) #salva os resultados
        return jsonify(report)
    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

@app.get("/api/history")
def api_history():
    "Retorna as últimaa análises realizadas"
    return jsonify(load_history())

if __name__ == "__main__":
    app.run( #o servidor fica disponivel somente no pc local, debug desativado pra evitar o debugger de desenvolvimento
        host="127.0.0.1",
        port=5000,
        debug=False
    )