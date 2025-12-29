"""
Mock Server para APIs externas.

Simula: BACEN DICT, AntiFraude, Notificações
"""

from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Mock Server - APIs Externas")

# ============================================================================
# DADOS MOCK
# ============================================================================

CHAVES_PIX: dict[str, dict] = {
    "11999999999": {"conta_id": "550e8400-e29b-41d4-a716-446655440001", "valida": True},
    "user@email.com": {"conta_id": "550e8400-e29b-41d4-a716-446655440002", "valida": True},
    "12345678900": {"conta_id": "550e8400-e29b-41d4-a716-446655440003", "valida": True},
}

# ============================================================================
# BACEN ENDPOINTS
# ============================================================================


@app.get("/bacen/chaves/{chave}/validar")
async def validar_chave_pix(chave: str) -> dict:
    """Valida se a chave PIX existe."""
    if chave in CHAVES_PIX:
        return {"valida": True, "chave": chave}
    return {"valida": False, "chave": chave}


@app.get("/bacen/chaves/{chave}")
async def buscar_conta_por_chave(chave: str) -> dict:
    """Busca conta pela chave PIX."""
    if chave not in CHAVES_PIX:
        raise HTTPException(status_code=404, detail="Chave não encontrada")

    return {
        "chave": chave,
        "conta_id": CHAVES_PIX[chave]["conta_id"],
    }


# ============================================================================
# ANTIFRAUDE ENDPOINTS
# ============================================================================


class AnaliseRequest(BaseModel):
    conta_origem_id: str
    conta_destino_id: str
    valor: str


@app.post("/antifraude/analise")
async def analisar_transacao(request: AnaliseRequest) -> dict:
    """Analisa transação em busca de fraude."""
    valor = Decimal(request.valor)

    # Regras simples de mock
    if valor >= Decimal("50000"):
        return {
            "aprovado": False,
            "risco": "critico",
            "motivo": "Valor acima do limite permitido",
            "score": 0.95,
        }

    if valor >= Decimal("10000"):
        return {
            "aprovado": True,
            "risco": "medio",
            "motivo": "Transação de alto valor - monitoramento ativo",
            "score": 0.6,
        }

    return {
        "aprovado": True,
        "risco": "baixo",
        "motivo": None,
        "score": 0.1,
    }


# ============================================================================
# NOTIFICACAO ENDPOINTS
# ============================================================================


class NotificacaoPixRequest(BaseModel):
    conta_id: str
    valor: str
    nome_pagador: str | None = None
    nome_destinatario: str | None = None


class NotificacaoEstornoRequest(BaseModel):
    conta_id: str
    valor: str
    transacao_id: str


NOTIFICACOES_ENVIADAS: list[dict] = []


@app.post("/notificacao/pix/recebido")
async def notificar_pix_recebido(request: NotificacaoPixRequest) -> dict:
    """Notifica PIX recebido."""
    NOTIFICACOES_ENVIADAS.append({"tipo": "pix_recebido", **request.model_dump()})
    return {"success": True, "message": "Notificação enviada"}


@app.post("/notificacao/pix/enviado")
async def notificar_pix_enviado(request: NotificacaoPixRequest) -> dict:
    """Notifica PIX enviado."""
    NOTIFICACOES_ENVIADAS.append({"tipo": "pix_enviado", **request.model_dump()})
    return {"success": True, "message": "Notificação enviada"}


@app.post("/notificacao/estorno/realizado")
async def notificar_estorno_realizado(request: NotificacaoEstornoRequest) -> dict:
    """Notifica estorno realizado."""
    NOTIFICACOES_ENVIADAS.append({"tipo": "estorno_realizado", **request.model_dump()})
    return {"success": True, "message": "Notificação enviada"}


@app.post("/notificacao/estorno/recebido")
async def notificar_estorno_recebido(request: NotificacaoEstornoRequest) -> dict:
    """Notifica estorno recebido."""
    NOTIFICACOES_ENVIADAS.append({"tipo": "estorno_recebido", **request.model_dump()})
    return {"success": True, "message": "Notificação enviada"}


# Endpoints auxiliares para testes/debug
@app.get("/notificacao/enviadas")
async def listar_notificacoes() -> dict:
    """Lista notificações enviadas (para debug)."""
    return {"notificacoes": NOTIFICACOES_ENVIADAS}


@app.delete("/notificacao/enviadas")
async def limpar_notificacoes() -> dict:
    """Limpa notificações (para testes)."""
    NOTIFICACOES_ENVIADAS.clear()
    return {"success": True}


# ============================================================================
# HEALTH CHECK
# ============================================================================


@app.get("/health")
async def health() -> dict:
    """Health check."""
    return {"status": "healthy"}
