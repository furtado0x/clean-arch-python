# NuBank Startup - Clean Architecture Example

Exemplo de implementação de Clean Architecture com Python, demonstrando o mesmo domínio sendo utilizado tanto em Django quanto em FastAPI.

## Estrutura do Projeto

```
nubank_startup/
├── domain/                     # Camada de Domínio (AGNÓSTICA)
│   ├── entities/               # Entidades ricas com comportamento
│   ├── value_objects/          # Objetos de valor imutáveis (Pydantic)
│   ├── events/                 # Domain Events
│   ├── exceptions/             # Exceções de domínio
│   ├── repositories/           # Interfaces (Ports)
│   └── services/               # Interfaces de serviços externos
│
├── application/                # Camada de Aplicação
│   ├── dtos/                   # Input/Output DTOs
│   ├── use_cases/              # Use Cases
│   └── steps/                  # Steps (Chain of Responsibility)
│
└── adapters/                   # Camada de Infraestrutura
    ├── containers.py           # Dependency Injection Container
    ├── gateways/               # Implementações mock de serviços
    ├── repositories/           # Repositórios in-memory
    ├── django/                 # Adaptadores Django
    └── fastapi/                # Adaptadores FastAPI
```

## Use Cases Implementados

### 1. RealizarPixUseCase

Realiza uma transferência PIX com os seguintes steps:

1. **ValidarChavePixStep** - Valida a chave PIX no BACEN
2. **VerificarContaAtivaStep** - Verifica se a conta origem está ativa
3. **VerificarSaldoStep** - Verifica saldo suficiente
4. **VerificarLimiteDiarioStep** - Verifica limite diário de PIX
5. **AnalisarAntiFraudeStep** - Análise de fraude
6. **ExecutarTransferenciaStep** - Executa a transferência
7. **NotificarDestinatarioStep** - Notifica o destinatário
8. **EmitirComprovanteStep** - Gera o comprovante

### 2. EstornarTransacaoUseCase

Estorna uma transação PIX com os seguintes steps:

1. **ValidarTransacaoExistenteStep** - Valida se a transação existe
2. **VerificarElegibilidadeEstornoStep** - Verifica regras de estorno
3. **VerificarSaldoDestinoStep** - Verifica saldo do destinatário
4. **ProcessarEstornoStep** - Processa o estorno
5. **NotificarPartesStep** - Notifica as partes

## Quick Start

### Opção 1: Via Docker (Recomendado)

```bash
# Subir todas as aplicações via Docker
make docker-up

# Ou subir apenas uma das APIs
make docker-fastapi   # FastAPI em http://localhost:8000
make docker-django    # Django em http://localhost:8001
```

### Opção 2: Desenvolvimento Local

```bash
# Setup completo (instala deps + sobe banco)
make setup

# Executar a API
make api

# Rodar testes
make test
```

## Comandos Disponíveis (Makefile)

```bash
make help              # Lista todos os comandos

# Instalação
make install           # Instala dependências base
make install-all       # Instala todas as dependências
make install-fastapi   # Instala deps do FastAPI
make install-django    # Instala deps do Django

# Docker - Aplicações
make docker-up         # Sobe todas as aplicações via Docker
make docker-down       # Para todos os containers
make docker-build      # Builda as imagens Docker
make docker-logs       # Mostra logs de todos os containers
make docker-fastapi    # Sobe apenas FastAPI via Docker
make docker-django     # Sobe apenas Django via Docker
make docker-restart    # Reinicia as aplicações (rebuild + up)
make docker-clean      # Remove containers, imagens e volumes

# Banco de Dados
make db-up             # Sobe o PostgreSQL
make db-down           # Para o PostgreSQL
make db-logs           # Mostra logs do banco
make db-reset          # Reseta o banco (APAGA DADOS)
make db-shell          # Acessa o psql
make pgadmin-up        # Sobe o PgAdmin

# API (Desenvolvimento Local)
make api               # Executa a API (sobe banco automaticamente)
make api-only          # Executa a API sem subir banco

# Testes
make test              # Todos os testes
make test-cov          # Testes com cobertura
make test-domain       # Apenas testes de domínio
make test-integration  # Apenas testes de integração

# Qualidade
make lint              # Executa linter
make lint-fix          # Lint com auto-fix
make format            # Formata código
make clean             # Remove arquivos temporários
```

## Instalação Manual

```bash
# Instalar dependências base
poetry install

# Com FastAPI + PostgreSQL
poetry install --with fastapi

# Com Django
poetry install --with django

# Para desenvolvimento (inclui pytest)
poetry install --with dev

# Tudo
poetry install --with django,fastapi,dev
```

## Banco de Dados (PostgreSQL via Docker)

**Importante:** Este projeto usa exclusivamente PostgreSQL. É necessário ter o Docker rodando.

```bash
# Subir o banco de dados
docker compose up -d postgres

# Verificar logs
docker compose logs -f postgres

# Parar
docker compose down

# Parar e remover volumes
docker compose down -v
```

### Acessando PgAdmin (opcional)

```bash
docker compose up -d pgadmin
```

Acesse: http://localhost:5050
- Email: admin@nubank.com
- Senha: admin123

## Executando via Docker (Containers)

A forma mais simples de executar as aplicações é via Docker:

```bash
# Subir todas as aplicações (PostgreSQL + FastAPI + Django + PgAdmin)
make docker-up

# Ou usando docker compose diretamente
docker compose up -d
```

### Serviços disponíveis:

| Serviço | URL | Descrição |
|---------|-----|-----------|
| FastAPI | http://localhost:8000 | API FastAPI (Swagger: /docs) |
| Django | http://localhost:8001 | API Django (Swagger: /docs/) |
| PostgreSQL | localhost:5432 | Banco de dados |
| PgAdmin | http://localhost:5050 | Interface de administração |

### Comandos Docker úteis:

```bash
# Buildar as imagens
make docker-build

# Ver logs
make docker-logs           # Todos os serviços
make docker-fastapi-logs   # Apenas FastAPI
make docker-django-logs    # Apenas Django

# Reiniciar com rebuild
make docker-restart

# Parar tudo
make docker-down

# Limpar tudo (containers, imagens e volumes)
make docker-clean
```

### Configuração de Ambiente

```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite conforme necessário
```

Variáveis disponíveis:
- `DATABASE_URL` - URL completa do banco
- `POSTGRES_USER` - Usuário do PostgreSQL
- `POSTGRES_PASSWORD` - Senha do PostgreSQL
- `POSTGRES_HOST` - Host do PostgreSQL (default: localhost)
- `POSTGRES_PORT` - Porta do PostgreSQL (default: 5432)
- `POSTGRES_DB` - Nome do banco de dados

## Executando os Testes

**Pré-requisito:** O PostgreSQL deve estar rodando via Docker.

```bash
# Subir o banco (se ainda não estiver rodando)
docker compose up -d postgres

# Todos os testes
poetry run pytest

# Com cobertura
poetry run pytest --cov=nubank_startup

# Apenas testes de domínio (não precisam do banco)
poetry run pytest tests/domain/

# Apenas testes de integração (precisam do banco)
poetry run pytest tests/adapters/
```

## Executando a API

### FastAPI

**Pré-requisito:** O PostgreSQL deve estar rodando via Docker.

```bash
# Subir o banco (se ainda não estiver rodando)
docker compose up -d postgres

# Executar a API
poetry run uvicorn nubank_startup.adapters.fastapi.app:app --reload
```

Acesse: http://localhost:8000/docs

### Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/health` | Health check |
| POST | `/api/v1/pix/` | Realizar PIX |
| POST | `/api/v1/pix/estorno` | Estornar transação |

## Conceitos Demonstrados

- **Clean Architecture** - Separação clara entre Domain, Application e Infrastructure
- **Domain-Driven Design** - Entities ricas, Value Objects, Domain Events
- **Repository Pattern** - Abstração de persistência
- **Use Case Pattern** - Orquestração de lógica de aplicação
- **Chain of Responsibility** - Steps que executam sequencialmente
- **Dependency Injection** - Container para gerenciar dependências
- **Dependency Inversion** - Domínio não depende de infraestrutura

## Diferenças da Arquitetura Tradicional

| Aspecto | Tradicional | Clean Architecture |
|---------|-------------|-------------------|
| Models | ORM com lógica | ORM anêmico, separado do Domain |
| Entities | Não existe | Classes ricas com comportamento |
| Value Objects | Não existe | Objetos imutáveis com validação |
| Use Cases | Views/Controllers | Classes dedicadas com Steps |
| Repositórios | Acesso direto ao ORM | Interfaces abstratas |

## Licença

MIT
