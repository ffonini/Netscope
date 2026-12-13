import ipaddress

ALLOWED_NETWORKS = [ #redes privadas e endereços de loopback (próprio computador) permitidos
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),  
    ipaddress.ip_network("172.16.0.0/12"), 
    ipaddress.ip_network("192.168.0.0/16"), 
    ipaddress.ip_network("::1/128"), 
    ipaddress.ip_network("fc00::/7"), 
]

MAX_PORTS = 256 #limite de portas por análise 

def validate_ip(address):
    "Valida o IP e verifica se ele pertence a uma rede permitida"
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        raise ValueError("Endereço de IP inválido")
    
    allowed = any(ip in network for network in ALLOWED_NETWORKS) #verifica se o endereço pertence a alguma rede autorizada
        if not allowed:
            raise ValueError("Somente endereços locais e privados são permitidos")
        return str(ip)

def validate_ports(start_port, end_port):
    "Valida o intervalo de portas informado pelo usuário"
    try:
        start = int(start_port)
        end = int(end_port)
    except (TypeError, ValueError):
        raise ValueError("Informe números válidos para as portas")
    if not (1 <= start <= 65535):
        raise ValueError("A porta inicial deve estar entre 1 e 65535")
    if not (1 <= end <= 65535):
        raise ValueError("A porta final deve estar entre 1 e 65535")
    if end < start:
        raise ValueError("A porta final não pode ser menor que a inicial")

    quantidade = end - start + 1

    if quantidade > MAX_PORTS:
        raise ValueError(f"O limite é de {MAX_PORTS} portas por análise")

    return start, end