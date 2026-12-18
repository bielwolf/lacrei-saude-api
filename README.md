# Lacrei Saúde API

API REST desenvolvida para o desafio técnico de back-end da Lacrei Saúde. O projeto oferece recursos para profissionais e agendamentos, com autenticação por token.

## Stack e tecnologias

- Python 3.13
- Django 5
- Django REST Framework
- Poetry
- PostgreSQL
- Gunicorn
- Docker e Docker Compose
- django-cors-headers
- Ruff
- Coverage
- GitHub Actions

## Estrutura do projeto

- `src/`: projeto Django, configurações e aplicações `providers` e `appointments`.
- `docker/`: arquivos de suporte à inicialização do container.
- `.github/workflows/ci.yml`: workflow de integração contínua.

## Pré-requisitos e configuração

Para executar em containers, tenha Docker e Docker Compose instalados. Python 3.13 e Poetry são necessários para executar as verificações e os testes localmente.

Copie o arquivo de exemplo para criar a configuração local:

```bash
cp .env.example .env
```

Edite o `.env` e substitua os valores de exemplo:

- `SECRET_KEY`: chave secreta obrigatória do Django; use um valor seguro e não o compartilhe.
- `DEBUG`: ativa (`TRUE`) ou desativa (`FALSE`) o modo de depuração.
- `ALLOWED_HOSTS`: nomes de host aceitos pelo Django, separados por vírgula.
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` e `POSTGRES_PORT`: nome, usuário, senha, host e porta do PostgreSQL.
- `CORS_ALLOWED_ORIGINS`: origens permitidas para requisições CORS, separadas por vírgula.

O Compose configura o host do banco como `db` dentro da rede dos containers. Para conectar a um PostgreSQL local fora dos containers, configure `POSTGRES_HOST` conforme o comentário do `.env.example`.

## Executar com Docker Compose

Na raiz do repositório, com o `.env` configurado, execute:

```bash
docker compose up -d --build
```

A aplicação fica disponível em `http://localhost:8000`. As rotas da API estão sob o prefixo `/api/`.

## Autenticação e endpoints principais

A API usa `TokenAuthentication` e exige autenticação por padrão. Envie o token no cabeçalho de cada requisição protegida:

```text
Authorization: Token <seu_token>
```

Rotas registradas:

- `GET/POST /api/professionals/`
- `GET/POST /api/appointments/`

Os routers também registram rotas de detalhe para cada recurso.

## Qualidade, testes e cobertura

Execute na raiz do repositório:

```bash
poetry run ruff check .
poetry run ruff format --check .
poetry run python src/manage.py check
poetry run coverage run src/manage.py test appointments providers --top-level-dir=src
poetry run coverage report
```

## Segurança, observabilidade e CI

- CORS não permite todas as origens: as origens aceitas são configuradas por `CORS_ALLOWED_ORIGINS`.
- O logging envia mensagens ao console por `StreamHandler`, com timestamp, nível, nome do logger e mensagem. Não inclua segredos nas mensagens de log.
- O GitHub Actions executa em `push` e `pull_request` para a branch `master`. O workflow contém os jobs `test-and-lint` (Ruff, verificação do Django, testes e cobertura) e `docker-build` (build da imagem Docker).
