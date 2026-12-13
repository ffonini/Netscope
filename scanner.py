import socket
import errno

CONNECT_TIMEOUT = 0.6 #tempo máximo de espera para estabelecer uma conexão
BANNER_TIMEOUT = 0.5 #tempo máximo para tentar obter informações do serviço

def get_service_name(port):
    "Retorna o nome convencional associado à porta TCP"
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "Desconhecido"

def get_banner(address, port):
    def get_banner(address, port):
    "Tenta obter uma identificação básica do serviço. Esta funcionalidade é destinada a serviços de teste em ambientes locais e autorizados."
    family = socket.AF_INET6 if ":" in address else socket.AF_INET
    try:
        with socket.socket(family, socket.SOCK_STREAM) as sock:
            sock.settimeout(BANNER_TIMEOUT)

            target = ( #cria o endereço de conexão conforme a versão do ip
                (address, port, 0, 0)
                if family == socket.AF_INET6
                else (address, port)
            )
            sock.connect(target)
            if port in (80, 8000, 8080): #para serviços http de laboratório, pede somente os cabeçalhos da resposta
                request = (
                    f"HEAD / HTTP/1.0\r\n"
                    f"Host: {address}\r\n"
                    f"Connection: close\r\n\r\n"
                )
                sock.sendall(request.encode("ascii"))
            response = sock.recv(512) #recebe uma pequena quantidade de dados
            banner = response.decode( #converte os bytes recebidos em txt
                "utf-8",
                errors="replace"
            ).strip()
            return banner[:200] if banner else None
    except (OSError, socket.timeout):
        return None
    
def scan_port(address, port):
    "Verifica individualmente uma porta TCP"
    family = socket.AF_INET6 if ":" in address else socket.AF_INET

    target = (
        (address, port, 0, 0)
        if family == socket.AF_INET6
        else (address, port)
    )
    with socket.socket(family, socket.SOCK_STREAM) as scanner:
        scanner.settimeout(CONNECT_TIMEOUT)
        result = scanner.connect_ex(target) #tenta estabelecer uma conexão TCP
        if result == 0: #conexão foi estabelecida
            return {
                "port": port,
                "status": "open",
                "service": get_service_name(port),
                "banner": get_banner(address, port)
            }
        
        refused_codes = {10061, errno.ECONNREFUSED} #códigos de conexão recusada no Windows e Unix
        if result in refused_codes:
            return {
                "port": port,
                "status": "closed",
                "service": get_service_name(port),
                "banner": None
            }
            return { #outros erros que não permitem afirmar que a porta esta fechada
                "port": port,
                "status": "no_response",
                "service": get_service_name(port),
                "banner": None
            }

def scan_ports(address, start_port, end_port):
    "Execute a verificação de todas as portas do intervalo"
    import time

    results = []
    start_time = time.perf_counter()

    for port in range(start_port, end_port + 1):
        result = scan_port(address, port)
        results.append(result)

    duration = round(time.perf_counter() - start_time, 2)
    summary = { #calcula a qtd de resultados por categoria
        "total": len(results),
        "open": sum(item["status"] == "open" for item in results),
        "closed": sum(item["status"] == "closed" for item in results),
        "no_response": sum(item["status"] == "no_response" for item in results)
    }
    return {
        "address": address,
        "start_port": start_port,
        "end_port": end_port,
        "duration_seconds": duration,
        "results": results,
        "summary": summary
    }