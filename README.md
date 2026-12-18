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

## Execução local (sem Docker) e Migrations

1. Configure o `.env` conforme a seção anterior. Para executar fora dos containers, configure `POSTGRES_HOST` para o endereço do PostgreSQL local e garanta que o banco esteja disponível.
2. Instale as dependências do projeto:

   ```bash
   poetry install
   ```

3. Aplique as migrations:

   ```bash
   poetry run python src/manage.py migrate
   ```

4. Inicie o servidor de desenvolvimento:

   ```bash
   poetry run python src/manage.py runserver
   ```

Os comandos Django são executados com `poetry run`, usando o ambiente do projeto.

## Modelagem e decisões técnicas

- Um `Professional` pode estar relacionado a várias `Appointment`: o campo `professional` em `Appointment` é uma `ForeignKey`.
- A relação usa `on_delete=models.PROTECT`. Assim, o banco impede excluir um profissional que ainda tenha consultas vinculadas, preservando o histórico. A API também trata essa tentativa e orienta desativar o profissional em vez de apagá-lo.
- O projeto usa `TokenAuthentication` do Django REST Framework. Para o escopo do desafio, é uma opção direta, integrada à stack já usada e suficiente para proteger os endpoints sem adicionar configuração e dependências de JWT ou API Key.

## Busca de consultas por profissional

Para listar consultas vinculadas a um profissional, use o endpoint de consultas com o parâmetro `professional`, informando o ID numérico do profissional:

```text
GET /api/appointments/?professional=<id>
```

O parâmetro é opcional para a listagem geral. Se `professional` não for um número, a API retorna um erro de validação.

## Estratégia de rollback

Para reverter uma alteração já publicada, crie um commit que desfaça o commit problemático e envie-o à branch `master`:

```bash
git revert <hash-do-commit>
git push origin master
```

Antes de reverter código que envolva migrations, confirme a compatibilidade entre a versão do código e o schema atual do PostgreSQL. Evite alterações destrutivas diretas em produção; revise as migrations e preserve um backup dos dados antes de qualquer operação que possa removê-los ou alterá-los.

## Uso de IA e Refatoração

A IA foi usada como apoio para orientação passo a passo, elaboração e revisão de rascunhos do CI e do README e revisão de código. Suas sugestões precisam ser conferidas contra o repositório: por exemplo, o CI deste projeto usa `manage.py test` (não `pytest`) e executa na branch `master` (não `main`). Imports, logging, rotas e comportamento de migrations também devem ser verificados manualmente. Neste README, os comandos, a branch, as rotas e a configuração de logging foram conferidos nos arquivos do projeto; a relação entre os modelos foi confirmada nos próprios models.

## Documentação interativa (OpenAPI / Swagger / Redoc)

A API expõe o schema OpenAPI e interfaces interativas via `drf-spectacular`:

- `GET /api/schema/` — Schema OpenAPI 3
- `GET /api/docs/` — Swagger UI
- `GET /api/redoc/` — Redoc

Para testar endpoints protegidos na interface, informe o cabeçalho `Authorization: Token <seu_token>`.

## Escopo opcional (não incluído nesta entrega)

- **Deploy em staging/produção:** priorizou-se reprodutibilidade local com Docker Compose e CI no GitHub Actions (`test-and-lint` e `docker-build`) para evitar dependência de ambiente externo na avaliação.
- **Integração com Asaas:** fora do escopo funcional principal de profissionais e consultas; o desenho previsto seguiria webhooks idempotentes e validação de assinatura.
