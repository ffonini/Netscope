const form = document.getElementById("scan-form");
const scanButton = document.getElementById("scan-button");
const errorMessage = document.getElementById("error-message");
const resultsBody = document.getElementById("results-body");
const exportButton = document.getElementById("export-button");
const refreshHistory = document.getElementById("refresh-history");

let latestReport = null;

const statusLabels = { //tradução dos estados retornados pelo python
    open: "ABERTA",
    closed: "FECHADA",
    no_response: "SEM RESPOSTA"
};

function showError(message) { //exibe mensagem de erro
    errorMessage.textContent = message;
    errorMessage.hidden = false;
}

function clearError() { //limpa mensagens de erro
    errorMessage.textContent = "";
    errorMessage.hidden = true;
}

function updateSummary(summary) { //atualiza os indicadores do front
    document.getElementById("total-count").textContent = summary.total;
    document.getElementById("open-count").textContent = summary.open;
    document.getElementById("closed-count").textContent = summary.closed;
    document.getElementById("no-response-count").textContent = summary.no_response;
}


function renderResults(report) { //exibe os resultados na varredura
    resultsBody.replaceChildren();

    report.results.forEach((item) => {
        const row = document.createElement("tr");
        const portCell = document.createElement("td");
        const serviceCell = document.createElement("td");
        const statusCell = document.createElement("td");
        const bannerCell = document.createElement("td");
        const badge = document.createElement("span");

        portCell.className = "port-number"; //num da porta
        portCell.textContent = item.port;

        serviceCell.textContent = item.service || "Desconhecido"; //serviço associado

        badge.className = `state ${item.status}`; //estado da porta
        badge.textContent = statusLabels[item.status] || item.status;
        statusCell.appendChild(badge);

        bannerCell.textContent = item.banner || "Não identificado" //inf obtidas pelo banner grabbing, textContent evita interpreta o conteúdo como html
        row.append(portCell, serviceCell, statusCell, bannerCell);
        resultsBody.appendChild(row);
    });
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearError();
    scanButton.disabled = true;
    scanButton.textContent = "Analisando...";
    exportButton.disabled = true;

    const payload = { //puxa os dados informados pelo usuário
        address: document.getElementById("address").value.trim(),
        start_port: document.getElementById("start-port").value,
        end_port: document.getElementById("end-port").value
    };
    try {
        const response = await fetch("/api/scan", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });
        const data = await response.json();
        if (!response.ok) { //verifica se o servidor retornou o erro
            throw new Error(
                data.error || "Erro ao realizar a análise"
            );
        }
        latestReport = data; //guarda o relatório atual
        updateSummary(data.summary); //atualiza os indicadores
        renderResults(data); //exibe os resultados
        document.getElementById("results-meta").textContent = `${data.address} | Portas ${data.start_port}-${data.end_port} | ${data.duration_seconds}s` //atualiza as informações da análise
        exportButton.disabled = false; //libera a exportação
        loadHistory(); //atualiza o histórico
    } catch (error) {
        showError(error.message);
    } finally { //reabilista o btn, independetemente do resultado
        scanButton.disabled = false;
        scanButton.textContent = "Iniciar varredura";
    }
});

exportButton.addEventListener("click", () => { //exporta o relatório em json
    if (!latestReport) return;
    const blob = new Blob(
        [JSON.stringify(latestReport, null, 4)],
        {type: "application/json"}
    );
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "netscope-report.json"
    link.click();
    URL.revokeObjectURL(url);
});

async function loadHistory() { //carrega o histórico armazenado no backend
    const historyList = document.getElementById("history-list")
    try {
        const response = await fetch("/api/history");
        if (!response.ok) {
            throw new Error("Não foi possível carregar o histórico");
        }
        const history = await response.json();
        historyList.replaceChildren();
        if (history.length === 0) {
            const empty = document.createElement("p");
            empty.className = "history-empty";
            empty.textContent = "Nenhuma análise registrada";

            historyList.appendChild(empty);
            return;
        }
        history.forEach((item) => {
            const element = document.createElement("div");
            element.className = "history-item";

            const description = document.createElement("div");
            const title = document.createElement("strong");
            const details = document.createElement("small");
            const count = document.createElement("span");

            title.textContent = item.address;
            details.textContent = `Portas ${item.start_port}-${item.end_port} · ${item.duration_seconds}s`;
            count.textContent = `${item.summary.open} abertas`
            description.append(title, details);
            element.append(description, count);
            historyList.appendChild(element);
        });
    } catch (error) {
        historyList.textContent = error.message;
    }
}

refreshHistory.addEventListener("click", loadHistory); //botão para atualizar o histórico manualmente
loadHistory(); //carrega o histórico assim que a página abre