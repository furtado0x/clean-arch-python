from decimal import Decimal
from uuid import uuid4

import pytest

from nubank_startup.domain.entities import Conta, ContaStatus, StatusTransacao, Transacao
from nubank_startup.domain.exceptions import (
    ContaBloqueadaException,
    EstornoNaoPermitidoException,
    LimiteDiarioExcedidoException,
    SaldoInsuficienteException,
)
from nubank_startup.domain.value_objects import ChavePix, Dinheiro, TipoChavePix


class TestConta:
    """Testes para a entidade Conta."""

    def criar_conta(
        self,
        saldo: Decimal = Decimal("1000.00"),
        limite_pix: Decimal = Decimal("5000.00"),
        status: ContaStatus = ContaStatus.ATIVA,
    ) -> Conta:
        return Conta(
            id=uuid4(),
            numero="12345-6",
            agencia="0001",
            usuario_id=uuid4(),
            saldo=Dinheiro(valor=saldo),
            limite_pix_diario=Dinheiro(valor=limite_pix),
            status=status,
        )

    def test_debitar_com_saldo_suficiente(self):
        conta = self.criar_conta(saldo=Decimal("1000.00"))
        valor = Dinheiro(valor=Decimal("300.00"))

        conta.debitar(valor)

        assert conta.saldo.valor == Decimal("700.00")

    def test_debitar_sem_saldo_suficiente(self):
        conta = self.criar_conta(saldo=Decimal("100.00"))
        valor = Dinheiro(valor=Decimal("300.00"))

        with pytest.raises(SaldoInsuficienteException):
            conta.debitar(valor)

    def test_debitar_conta_bloqueada(self):
        conta = self.criar_conta(status=ContaStatus.BLOQUEADA)
        valor = Dinheiro(valor=Decimal("100.00"))

        with pytest.raises(ContaBloqueadaException):
            conta.debitar(valor)

    def test_creditar(self):
        conta = self.criar_conta(saldo=Decimal("1000.00"))
        valor = Dinheiro(valor=Decimal("500.00"))

        conta.creditar(valor)

        assert conta.saldo.valor == Decimal("1500.00")

    def test_creditar_conta_bloqueada(self):
        conta = self.criar_conta(status=ContaStatus.BLOQUEADA)
        valor = Dinheiro(valor=Decimal("100.00"))

        with pytest.raises(ContaBloqueadaException):
            conta.creditar(valor)

    def test_verificar_limite_diario_dentro_limite(self):
        conta = self.criar_conta(limite_pix=Decimal("5000.00"))
        valor = Dinheiro(valor=Decimal("1000.00"))
        total_usado = Dinheiro(valor=Decimal("2000.00"))

        # Não deve lançar exceção
        conta.verificar_limite_diario(valor, total_usado)

    def test_verificar_limite_diario_excedido(self):
        conta = self.criar_conta(limite_pix=Decimal("5000.00"))
        valor = Dinheiro(valor=Decimal("4000.00"))
        total_usado = Dinheiro(valor=Decimal("2000.00"))

        with pytest.raises(LimiteDiarioExcedidoException):
            conta.verificar_limite_diario(valor, total_usado)

    def test_bloquear_conta(self):
        conta = self.criar_conta()
        assert conta.esta_ativa()

        conta.bloquear()

        assert not conta.esta_ativa()
        assert conta.status == ContaStatus.BLOQUEADA

    def test_desbloquear_conta(self):
        conta = self.criar_conta(status=ContaStatus.BLOQUEADA)
        assert not conta.esta_ativa()

        conta.desbloquear()

        assert conta.esta_ativa()


class TestTransacao:
    """Testes para a entidade Transacao."""

    def criar_transacao(
        self,
        status: StatusTransacao = StatusTransacao.PENDENTE,
    ) -> Transacao:
        return Transacao.criar_pix(
            id=uuid4(),
            valor=Dinheiro(valor=Decimal("100.00")),
            conta_origem_id=uuid4(),
            conta_destino_id=uuid4(),
            chave_pix_destino=ChavePix.criar_email("teste@email.com"),
            descricao="Teste PIX",
        )

    def test_criar_pix(self):
        transacao = self.criar_transacao()

        assert transacao.status == StatusTransacao.PENDENTE
        assert transacao.valor.valor == Decimal("100.00")

    def test_aprovar_transacao(self):
        transacao = self.criar_transacao()

        transacao.aprovar()

        assert transacao.status == StatusTransacao.APROVADA
        assert transacao.data_efetivacao is not None

    def test_recusar_transacao(self):
        transacao = self.criar_transacao()

        transacao.recusar()

        assert transacao.status == StatusTransacao.RECUSADA

    def test_marcar_como_estornada(self):
        transacao = self.criar_transacao()
        transacao.aprovar()

        transacao.marcar_como_estornada()

        assert transacao.status == StatusTransacao.ESTORNADA

    def test_nao_pode_estornar_transacao_pendente(self):
        transacao = self.criar_transacao()

        with pytest.raises(EstornoNaoPermitidoException):
            transacao.marcar_como_estornada()

    def test_pode_ser_estornada_apenas_aprovada(self):
        transacao = self.criar_transacao()
        assert not transacao.pode_ser_estornada()

        transacao.aprovar()
        assert transacao.pode_ser_estornada()

        transacao.marcar_como_estornada()
        assert not transacao.pode_ser_estornada()

    def test_criar_estorno(self):
        transacao_original = self.criar_transacao()
        transacao_original.aprovar()

        estorno = Transacao.criar_estorno(
            id=uuid4(),
            transacao_original=transacao_original,
        )

        assert estorno.transacao_original_id == transacao_original.id
        assert estorno.valor == transacao_original.valor
        # No estorno, origem e destino são invertidos
        assert estorno.conta_origem_id == transacao_original.conta_destino_id
        assert estorno.conta_destino_id == transacao_original.conta_origem_id
