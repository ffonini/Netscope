import json
from pathlib import Path 

HISTORY_FILE = Path(__file__).parent / "database" / "history.json" #loc do arquivo de histórico
MAX_HISTORY = 50 #qtd máxima de análises armazenadas

def load_history():
    "Carrega o histórico armazenado no JSON"
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8")as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def save_history(report):
    "Adiciona uma nova análise ao histórico"
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True) #garante que o databse exista
    history = load_history()
    history.insert(0, report) #insere a análise mais recente no início
    history = history[:MAX_HISTORY] #mantém somente os últimos 50 registros

    with open(HISTORY_FILE, "w", encoding="utf-8") as file: #salva histórico atualizado
        json.dump(history, file, indent=4, ensure_ascii=False)
    return history