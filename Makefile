.PHONY: help install install-all db-up db-down db-logs db-reset api test test-cov test-domain test-integration lint format clean docker-build docker-up docker-down docker-logs docker-fastapi docker-django docker-fastapi-logs docker-django-logs docker-restart docker-clean

# Variáveis
DOCKER_COMPOSE = docker compose
POETRY = poetry run
APP = nubank_startup.adapters.fastapi.app:app

# Cores para output
GREEN = \033[0;32m
YELLOW = \033[0;33m
NC = \033[0m # No Color

help: ## Mostra esta ajuda
	@echo "$(GREEN)NuBank Startup - Comandos disponíveis:$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# ==================== Instalação ====================

install: ## Instala dependências base
	poetry install

install-all: ## Instala todas as dependências (django, fastapi, dev)
	poetry install --with django,fastapi,dev

install-fastapi: ## Instala dependências do FastAPI
	poetry install --with fastapi,dev

install-django: ## Instala dependências do Django
	poetry install --with django,dev

# ==================== Docker / Banco de Dados ====================

db-up: ## Sobe o PostgreSQL via Docker
	$(DOCKER_COMPOSE) up -d postgres
	@echo "$(GREEN)PostgreSQL iniciado em localhost:5432$(NC)"

db-down: ## Para o PostgreSQL
	$(DOCKER_COMPOSE) down

db-logs: ## Mostra logs do PostgreSQL
	$(DOCKER_COMPOSE) logs -f postgres

db-reset: ## Remove volumes e recria o banco (APAGA TODOS OS DADOS)
	$(DOCKER_COMPOSE) down -v
	$(DOCKER_COMPOSE) up -d postgres
	@echo "$(GREEN)Banco de dados resetado$(NC)"

db-shell: ## Acessa o shell do PostgreSQL
	$(DOCKER_COMPOSE) exec postgres psql -U nubank -d nubank_startup

pgadmin-up: ## Sobe o PgAdmin
	$(DOCKER_COMPOSE) up -d pgadmin
	@echo "$(GREEN)PgAdmin disponível em http://localhost:5050$(NC)"
	@echo "Email: admin@nubank.com | Senha: admin123"

# ==================== Docker / Aplicações ====================

docker-build: ## Builda as imagens Docker (FastAPI e Django)
	$(DOCKER_COMPOSE) build fastapi django
	@echo "$(GREEN)Imagens Docker construídas$(NC)"

docker-up: ## Sobe todas as aplicações via Docker
	$(DOCKER_COMPOSE) up -d
	@echo "$(GREEN)Serviços Docker iniciados:$(NC)"
	@echo "  FastAPI: http://localhost:8000 (Swagger: /docs)"
	@echo "  Django:  http://localhost:8001 (Swagger: /docs/)"
	@echo "  PgAdmin: http://localhost:5050"

docker-down: ## Para todos os containers
	$(DOCKER_COMPOSE) down

docker-logs: ## Mostra logs de todos os containers
	$(DOCKER_COMPOSE) logs -f

docker-fastapi: ## Sobe apenas FastAPI via Docker (com banco)
	$(DOCKER_COMPOSE) up -d postgres fastapi
	@echo "$(GREEN)FastAPI iniciado em http://localhost:8000$(NC)"

docker-django: ## Sobe apenas Django via Docker (com banco)
	$(DOCKER_COMPOSE) up -d postgres django
	@echo "$(GREEN)Django iniciado em http://localhost:8001$(NC)"

docker-fastapi-logs: ## Mostra logs do FastAPI
	$(DOCKER_COMPOSE) logs -f fastapi

docker-django-logs: ## Mostra logs do Django
	$(DOCKER_COMPOSE) logs -f django

docker-restart: ## Reinicia as aplicações (rebuild + up)
	$(DOCKER_COMPOSE) down
	$(DOCKER_COMPOSE) build fastapi django
	$(DOCKER_COMPOSE) up -d
	@echo "$(GREEN)Serviços Docker reiniciados$(NC)"

docker-clean: ## Remove containers, imagens e volumes
	$(DOCKER_COMPOSE) down -v --rmi local
	@echo "$(GREEN)Containers, imagens e volumes removidos$(NC)"

# ==================== API FastAPI ====================

api: db-up ## Executa a API FastAPI (sobe o banco automaticamente)
	@echo "$(GREEN)Iniciando FastAPI em http://localhost:8000$(NC)"
	@echo "Docs: http://localhost:8000/docs"
	$(POETRY) uvicorn $(APP) --reload

api-only: ## Executa a API FastAPI sem subir o banco
	$(POETRY) uvicorn $(APP) --reload

# ==================== API Django ====================

django: db-up migrate ## Executa a API Django (sobe o banco automaticamente)
	@echo "$(GREEN)Iniciando Django em http://localhost:8001$(NC)"
	@echo "Docs: http://localhost:8001/docs/"
	$(POETRY) python manage.py runserver 8001

django-only: ## Executa a API Django sem subir o banco
	$(POETRY) python manage.py runserver 8001

migrate: ## Executa as migrations do Django
	$(POETRY) python manage.py migrate

makemigrations: ## Cria novas migrations do Django
	$(POETRY) python manage.py makemigrations

# ==================== Ambas APIs ====================

all: db-up migrate ## Executa Django e FastAPI simultaneamente
	@echo "$(GREEN)Iniciando ambas as APIs:$(NC)"
	@echo "  FastAPI: http://localhost:8000 (Swagger: /docs)"
	@echo "  Django:  http://localhost:8001 (Swagger: /docs/)"
	@echo ""
	$(POETRY) uvicorn $(APP) --reload --port 8000 & \
	$(POETRY) python manage.py runserver 8001 & \
	wait

# ==================== Testes ====================

test: db-up ## Executa todos os testes
	$(POETRY) pytest

test-cov: db-up ## Executa testes com cobertura
	$(POETRY) pytest --cov=nubank_startup --cov-report=term-missing

test-domain: ## Executa apenas testes de domínio (não precisa do banco)
	$(POETRY) pytest tests/domain/ -v

test-integration: db-up ## Executa apenas testes de integração
	$(POETRY) pytest tests/adapters/ -v

test-watch: db-up ## Executa testes em modo watch (requer pytest-watch)
	$(POETRY) ptw

# ==================== Qualidade de Código ====================

lint: ## Executa o linter (ruff)
	$(POETRY) ruff check .

lint-fix: ## Executa o linter e corrige automaticamente
	$(POETRY) ruff check . --fix

format: ## Formata o código (ruff)
	$(POETRY) ruff format .

check: lint ## Verifica lint e formatação
	$(POETRY) ruff format . --check

# ==================== Utilidades ====================

clean: ## Remove arquivos temporários
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	@echo "$(GREEN)Arquivos temporários removidos$(NC)"

setup: install-all db-up ## Setup completo do projeto
	@echo "$(GREEN)Projeto configurado com sucesso!$(NC)"
	@echo "Execute 'make api' para iniciar a API"
