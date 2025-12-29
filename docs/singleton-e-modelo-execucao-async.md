# Singleton e Modelo de Execução Async em Python (FastAPI/Uvicorn)

## Índice

1. [O Problema: Como o Singleton mantém uma única instância?](#o-problema)
2. [Arquitetura de Execução](#arquitetura-de-execução)
3. [O Ciclo de Vida do Processo](#o-ciclo-de-vida-do-processo)
4. [Event Loop e Concorrência](#event-loop-e-concorrência)
5. [Por que o Singleton Funciona](#por-que-o-singleton-funciona)
6. [Múltiplos Workers: O Singleton Quebra?](#múltiplos-workers)
7. [Exemplos Práticos](#exemplos-práticos)
8. [Armadilhas Comuns](#armadilhas-comuns)

---

## O Problema

Quando subimos uma aplicação FastAPI com Uvicorn, surgem dúvidas:

- Cada requisição roda o código separadamente?
- Como o Singleton mantém uma única instância para várias requisições?
- Onde entra o fato do FastAPI ser async?

---

## Arquitetura de Execução

### Visão Geral

```
                              SISTEMA OPERACIONAL
    ┌─────────────────────────────────────────────────────────────────┐
    │                                                                 │
    │   ┌─────────────────────────────────────────────────────────┐   │
    │   │                   PROCESSO PYTHON (PID 1234)            │   │
    │   │                                                         │   │
    │   │   ┌─────────────────────────────────────────────────┐   │   │
    │   │   │                  MEMÓRIA HEAP                   │   │   │
    │   │   │                                                 │   │   │
    │   │   │   ┌───────────────┐    ┌───────────────┐       │   │   │
    │   │   │   │   Singleton   │    │   FastAPI     │       │   │   │
    │   │   │   │   DatabaseConn│    │   App Object  │       │   │   │
    │   │   │   │   (0x7f8a...)  │    │   (0x7f8b...) │       │   │   │
    │   │   │   └───────────────┘    └───────────────┘       │   │   │
    │   │   │                                                 │   │   │
    │   │   │   ┌───────────────┐    ┌───────────────┐       │   │   │
    │   │   │   │   Módulos     │    │   Variáveis   │       │   │   │
    │   │   │   │   Importados  │    │   Globais     │       │   │   │
    │   │   │   └───────────────┘    └───────────────┘       │   │   │
    │   │   └─────────────────────────────────────────────────┘   │   │
    │   │                                                         │   │
    │   │   ┌─────────────────────────────────────────────────┐   │   │
    │   │   │              THREAD PRINCIPAL                   │   │   │
    │   │   │                                                 │   │   │
    │   │   │   ┌─────────────────────────────────────────┐   │   │   │
    │   │   │   │           EVENT LOOP (asyncio)          │   │   │   │
    │   │   │   │                                         │   │   │   │
    │   │   │   │  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐       │   │   │   │
    │   │   │   │  │Task1│ │Task2│ │Task3│ │Task4│       │   │   │   │
    │   │   │   │  │Req A│ │Req B│ │Req C│ │Req D│       │   │   │   │
    │   │   │   │  └─────┘ └─────┘ └─────┘ └─────┘       │   │   │   │
    │   │   │   └─────────────────────────────────────────┘   │   │   │
    │   │   └─────────────────────────────────────────────────┘   │   │
    │   └─────────────────────────────────────────────────────────┘   │
    │                                                                 │
    └─────────────────────────────────────────────────────────────────┘
```

### Componentes

| Componente | Descrição |
|------------|-----------|
| **Processo** | Instância do Python rodando seu código. Tem memória isolada. |
| **Heap** | Área de memória onde objetos Python vivem (incluindo Singletons). |
| **Thread Principal** | Onde o event loop roda. FastAPI usa principalmente uma thread. |
| **Event Loop** | Gerenciador de tarefas assíncronas. Multiplica tasks em uma thread. |
| **Tasks** | Corrotinas executando. Cada requisição vira uma task. |

---

## O Ciclo de Vida do Processo

### 1. Startup (Acontece UMA vez)

```bash
$ uvicorn main:app --host 0.0.0.0 --port 8000
```

```python
# main.py - Este código executa UMA VEZ quando o processo inicia

from fastapi import FastAPI

# 1. Python importa o módulo
# 2. Cria o objeto FastAPI (vive na heap)
app = FastAPI()

# 3. Singleton é instanciado (vive na heap)
class DatabaseConnection:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            print(">>> Criando conexão com banco (acontece 1x)")
            cls._instance = super().__new__(cls)
            cls._instance.pool = create_connection_pool()
        return cls._instance

# 4. Esta linha executa no import, criando a instância
db = DatabaseConnection()

# 5. Decoradores registram rotas no objeto app
@app.get("/users")
async def get_users():
    return db.query("SELECT * FROM users")
```

**Output no terminal:**
```
>>> Criando conexão com banco (acontece 1x)
INFO:     Started server process [1234]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 2. Runtime (Acontece MUITAS vezes)

```
Requisição HTTP ──► Uvicorn ──► Cria Task ──► Executa Handler ──► Resposta
                                   │
                                   ▼
                        Event Loop adiciona à fila
```

Cada requisição:
- **NÃO** reimporta os módulos
- **NÃO** recria o Singleton
- **NÃO** reinicia a aplicação
- Apenas executa a função handler como uma task

---

## Event Loop e Concorrência

### O Modelo Mental Correto

```
        ┌─────────────────────────────────────────────────────────┐
        │                    EVENT LOOP                           │
        │                                                         │
Tempo   │  ════════════════════════════════════════════════►     │
        │                                                         │
        │  Task A: ▓▓▓░░░░░░░░░░░▓▓▓░░░░░░░░▓▓▓                  │
        │              │           │          │                   │
        │              await       await      done                │
        │                                                         │
        │  Task B:     ▓▓▓▓░░░░░░░░░▓▓▓▓                         │
        │                  │         │                            │
        │                  await     done                         │
        │                                                         │
        │  Task C:              ▓▓▓▓▓▓▓░░░░░░▓▓▓                 │
        │                             │        │                  │
        │                             await    done               │
        │                                                         │
        │  ▓ = executando código    ░ = suspenso (aguardando I/O) │
        └─────────────────────────────────────────────────────────┘
```

### Async vs Sync: A Diferença Crucial

```python
# ❌ SÍNCRONO - Bloqueia TUDO
import time

@app.get("/slow-sync")
def slow_sync():
    time.sleep(5)  # Thread TRAVA. Nenhuma requisição é atendida.
    return {"status": "done"}

# Linha do tempo com 3 requisições simultâneas:
# Req A: |████████████████████|
# Req B:                      |████████████████████|
# Req C:                                            |████████████████████|
# Total: 15 segundos para processar 3 requisições
```

```python
# ✅ ASSÍNCRONO - Não bloqueia
import asyncio

@app.get("/slow-async")
async def slow_async():
    await asyncio.sleep(5)  # Task suspende. Outras continuam.
    return {"status": "done"}

# Linha do tempo com 3 requisições simultâneas:
# Req A: |████████████████████|
# Req B: |████████████████████|
# Req C: |████████████████████|
# Total: ~5 segundos para processar 3 requisições (paralelo)
```

### Como o await Funciona

```python
async def processar_pedido(pedido_id: int):
    # 1. Código síncrono executa normalmente
    pedido = validar_pedido(pedido_id)

    # 2. await = "suspenda esta task, faça outras coisas,
    #            e me acorde quando o I/O terminar"
    usuario = await db.fetch_user(pedido.user_id)
    #                 ▲
    #                 │
    #    Aqui a task SUSPENDE e o event loop
    #    pode executar outras tasks enquanto
    #    espera a resposta do banco de dados

    # 3. Quando o I/O completa, continua daqui
    return {"pedido": pedido, "usuario": usuario}
```

---

## Por que o Singleton Funciona

### A Chave: Memória Compartilhada

```python
# container.py
class Container:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.db = DatabaseConnection()
            cls._instance.cache = RedisCache()
        return cls._instance

# Este objeto vive na HEAP do processo
container = Container()
```

```python
# routes/users.py
from container import container  # Importa o MESMO objeto

@app.get("/users/{id}")
async def get_user(id: int):
    # container aqui é o MESMO objeto de memória
    # Endereço: 0x7f8a1234abcd (exemplo)
    return await container.db.fetch_user(id)
```

```python
# routes/orders.py
from container import container  # Importa o MESMO objeto

@app.get("/orders/{id}")
async def get_order(id: int):
    # container aqui também é 0x7f8a1234abcd
    # É LITERALMENTE o mesmo objeto na memória
    return await container.db.fetch_order(id)
```

### Prova Visual

```python
@app.get("/debug/singleton")
async def debug_singleton():
    from container import container
    return {
        "container_id": id(container),      # Ex: 140234567890
        "db_id": id(container.db),          # Ex: 140234567891
        "cache_id": id(container.cache),    # Ex: 140234567892
    }
```

Chame este endpoint 100 vezes - os IDs serão SEMPRE os mesmos.

---

## Múltiplos Workers

### O Problema

```bash
# Isso cria 4 processos SEPARADOS
uvicorn main:app --workers 4
```

```
                    ┌─────────────────────┐
                    │   Master Process    │
                    │     (Uvicorn)       │
                    └──────────┬──────────┘
                               │
           ┌───────────────────┼───────────────────┐
           │                   │                   │
           ▼                   ▼                   ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│   Worker 1       │ │   Worker 2       │ │   Worker 3       │
│   PID: 1001      │ │   PID: 1002      │ │   PID: 1003      │
│                  │ │                  │ │                  │
│ ┌──────────────┐ │ │ ┌──────────────┐ │ │ ┌──────────────┐ │
│ │  Singleton   │ │ │ │  Singleton   │ │ │ │  Singleton   │ │
│ │  Instância A │ │ │ │  Instância B │ │ │ │  Instância C │ │
│ │  0x7f8a...   │ │ │ │  0x7f8b...   │ │ │ │  0x7f8c...   │ │
│ └──────────────┘ │ │ └──────────────┘ │ │ └──────────────┘ │
│                  │ │                  │ │                  │
│  Event Loop 1    │ │  Event Loop 2    │ │  Event Loop 3    │
└──────────────────┘ └──────────────────┘ └──────────────────┘
```

**Cada processo tem sua própria memória!** O Singleton é único *dentro de cada processo*, mas existem N instâncias no total (uma por worker).

### Quando Isso É Um Problema?

```python
# ❌ PROBLEMA: Estado em memória
class Counter:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.count = 0
        return cls._instance

    def increment(self):
        self.count += 1
        return self.count

# Worker 1: count = 1, 2, 3, 4...
# Worker 2: count = 1, 2, 3...      # Contagem separada!
# Worker 3: count = 1, 2...          # Cada um tem seu contador
```

### Soluções

```python
# ✅ SOLUÇÃO 1: Redis para estado compartilhado
class Counter:
    def __init__(self):
        self.redis = Redis()

    async def increment(self):
        return await self.redis.incr("global_counter")

# ✅ SOLUÇÃO 2: Banco de dados
class Counter:
    def __init__(self):
        self.db = Database()

    async def increment(self):
        return await self.db.execute(
            "UPDATE counters SET value = value + 1 RETURNING value"
        )
```

---

## Exemplos Práticos

### Exemplo 1: Connection Pool como Singleton

```python
# database.py
import asyncpg
from typing import Optional

class DatabasePool:
    _instance: Optional["DatabasePool"] = None
    _pool: Optional[asyncpg.Pool] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def connect(self, dsn: str):
        """Chamado uma vez no startup da aplicação."""
        if self._pool is None:
            self._pool = await asyncpg.create_pool(
                dsn,
                min_size=5,
                max_size=20
            )

    async def disconnect(self):
        """Chamado no shutdown da aplicação."""
        if self._pool:
            await self._pool.close()

    async def fetch(self, query: str, *args):
        """Usa conexão do pool - thread-safe e async-safe."""
        async with self._pool.acquire() as conn:
            return await conn.fetch(query, *args)

# Singleton global
db = DatabasePool()
```

```python
# main.py
from fastapi import FastAPI
from database import db

app = FastAPI()

@app.on_event("startup")
async def startup():
    await db.connect("postgresql://localhost/mydb")

@app.on_event("shutdown")
async def shutdown():
    await db.disconnect()

@app.get("/users")
async def get_users():
    # db é o mesmo objeto em todas as requisições
    # pool gerencia conexões automaticamente
    return await db.fetch("SELECT * FROM users")
```

### Exemplo 2: Container de Dependências

```python
# container.py
class Container:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def init(self, settings):
        if self._initialized:
            return

        self.settings = settings
        self.db = DatabasePool()
        self.cache = RedisCache(settings.redis_url)
        self.email_service = EmailService(settings.smtp_config)
        self._initialized = True

container = Container()
```

```python
# main.py
from container import container
from settings import Settings

@app.on_event("startup")
async def startup():
    settings = Settings()
    container.init(settings)
    await container.db.connect(settings.database_url)

# Qualquer módulo pode usar:
from container import container

async def send_welcome_email(user):
    await container.email_service.send(
        to=user.email,
        template="welcome"
    )
```

---

## Armadilhas Comuns

### 1. Estado Mutável Compartilhado

```python
# ❌ PERIGO: Lista compartilhada entre requisições
class RequestLogger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.requests = []  # Compartilhado!
        return cls._instance

logger = RequestLogger()

@app.get("/log")
async def log_request():
    logger.requests.append(datetime.now())  # Memory leak!
    return {"total": len(logger.requests)}
    # Lista cresce infinitamente até o processo morrer
```

```python
# ✅ CORRETO: Usar armazenamento externo ou limpar periodicamente
class RequestLogger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.redis = Redis()
        return cls._instance

    async def log(self):
        await self.redis.incr("request_count")
```

### 2. Código Bloqueante em Funções Async

```python
# ❌ PÉSSIMO: Bloqueia o event loop inteiro
@app.get("/process")
async def process_data():
    result = heavy_cpu_computation()  # Bloqueia!
    return result

# ✅ CORRETO: Executar em thread pool
from fastapi.concurrency import run_in_threadpool

@app.get("/process")
async def process_data():
    result = await run_in_threadpool(heavy_cpu_computation)
    return result
```

### 3. Assumir Singleton Global com Múltiplos Workers

```python
# ❌ PROBLEMA: Não funciona com múltiplos workers
class RateLimiter:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.requests = {}  # Em memória local
        return cls._instance

# ✅ CORRETO: Usar Redis
class RateLimiter:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.redis = Redis()
        return cls._instance

    async def is_allowed(self, user_id: str) -> bool:
        key = f"rate:{user_id}"
        count = await self.redis.incr(key)
        if count == 1:
            await self.redis.expire(key, 60)
        return count <= 100
```

---

## Resumo

| Aspecto | Comportamento |
|---------|---------------|
| **Código de módulo** | Executa uma vez por processo (no import) |
| **Singleton** | Uma instância por processo |
| **Requisições** | Viram tasks no mesmo event loop |
| **Memória** | Compartilhada dentro do processo |
| **Múltiplos workers** | Cada um tem memória isolada |
| **Async/await** | Suspende task, não bloqueia processo |

### Regras de Ouro

1. **Singleton é por processo** - Com N workers, existem N instâncias
2. **Use async para I/O** - Nunca bloqueie o event loop
3. **Estado compartilhado vai no Redis/DB** - Não confie na memória local
4. **Connection pools são perfeitos para Singleton** - Gerenciam recursos eficientemente
