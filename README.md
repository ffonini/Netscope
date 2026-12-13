# NetScope | TCP Port Scanner

Scanner de portas TCP com interface web, desenvolvido em Python e Flask.

Projeto educacional voltado ao aprendizado de redes de computadores, comunicação TCP e fundamentos de cibersegurança.

## Funcionalidades

- Identificação de portas TCP abertas, fechadas ou sem resposta.
- Validação de endereços IP e restrição a redes privadas e locais.
- Identificação de serviços e banner grabbing básico.
- Histórico de análises e exportação de relatórios em JSON.
- Interface web responsiva.
- Testes automatizados e cabeçalhos HTTP de segurança.

## Tecnologias

- **Backend:** Python, Flask e Socket.
- **Frontend:** HTML5, CSS3 e JavaScript.
- **Armazenamento:** JSON.
- **Testes:** Pytest.
- **Versionamento:** Git e GitHub.

## Instalação e execução

**Requisitos:** Python 3.10 ou superior e Git.

1. Clone o repositório:

```bash
git clone URL_DO_REPOSITORIO
cd netscope
```

2. Crie e ative o ambiente virtual (Windows):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

4. Inicie a aplicação:

```bash
python app.py
```

Acesse: http://127.0.0.1:5000

## Testes

Execute os testes automatizados:

```bash
python -m pytest -v
```

Para testar o scanner localmente, abra outro terminal e execute:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Na interface do NetScope, configure:

- **Endereço IP:** 127.0.0.1
- **Porta inicial:** 8000
- **Porta final:** 8000

A porta deverá ser identificada como aberta.

## Limitações e segurança

- Permite apenas endereços IP locais e privados.
- Limite de 256 portas por análise.
- Verificações TCP sequenciais.
- Banner grabbing básico, sem identificação automática de vulnerabilidades.
- Histórico armazenado localmente em JSON.

O NetScope foi desenvolvido exclusivamente para fins educacionais.

Utilize somente em dispositivos e redes próprios ou com autorização explícita.

O servidor Flask é executado apenas em localhost e não deve ser utilizado em produção.
