from decimal import Decimal

import pytest

from nubank_startup.domain.value_objects import CPF, ChavePix, Dinheiro, TipoChavePix


class TestDinheiro:
    """Testes para o Value Object Dinheiro."""

    def test_criar_dinheiro(self):
        dinheiro = Dinheiro(valor=Decimal("100.50"))
        assert dinheiro.valor == Decimal("100.50")

    def test_criar_dinheiro_de_float(self):
        dinheiro = Dinheiro(valor=100.5)
        assert dinheiro.valor == Decimal("100.50")

    def test_criar_dinheiro_de_string(self):
        dinheiro = Dinheiro(valor="100.50")
        assert dinheiro.valor == Decimal("100.50")

    def test_dinheiro_zero(self):
        dinheiro = Dinheiro.zero()
        assert dinheiro.valor == Decimal("0.00")
        assert dinheiro.eh_zero()

    def test_soma_dinheiro(self):
        d1 = Dinheiro(valor=Decimal("100.00"))
        d2 = Dinheiro(valor=Decimal("50.00"))
        resultado = d1 + d2
        assert resultado.valor == Decimal("150.00")

    def test_subtracao_dinheiro(self):
        d1 = Dinheiro(valor=Decimal("100.00"))
        d2 = Dinheiro(valor=Decimal("30.00"))
        resultado = d1 - d2
        assert resultado.valor == Decimal("70.00")

    def test_comparacao_maior(self):
        d1 = Dinheiro(valor=Decimal("100.00"))
        d2 = Dinheiro(valor=Decimal("50.00"))
        assert d1 > d2
        assert not d2 > d1

    def test_eh_suficiente_para(self):
        saldo = Dinheiro(valor=Decimal("100.00"))
        valor = Dinheiro(valor=Decimal("50.00"))
        assert saldo.eh_suficiente_para(valor)

        valor_maior = Dinheiro(valor=Decimal("150.00"))
        assert not saldo.eh_suficiente_para(valor_maior)

    def test_str_formatado(self):
        dinheiro = Dinheiro(valor=Decimal("1234.56"))
        assert "1.234,56" in str(dinheiro)


class TestCPF:
    """Testes para o Value Object CPF."""

    def test_criar_cpf_valido(self):
        cpf = CPF(numero="529.982.247-25")
        assert cpf.numero == "52998224725"

    def test_cpf_formatado(self):
        cpf = CPF(numero="52998224725")
        assert cpf.formatado() == "529.982.247-25"

    def test_cpf_invalido_digitos_iguais(self):
        with pytest.raises(ValueError, match="CPF inválido"):
            CPF(numero="111.111.111-11")

    def test_cpf_invalido_tamanho(self):
        with pytest.raises(ValueError, match="CPF deve ter 11 dígitos"):
            CPF(numero="123456")

    def test_cpf_invalido_digito_verificador(self):
        with pytest.raises(ValueError, match="CPF inválido"):
            CPF(numero="529.982.247-26")  # Dígito errado


class TestChavePix:
    """Testes para o Value Object ChavePix."""

    def test_criar_chave_cpf(self):
        chave = ChavePix.criar_cpf("529.982.247-25")
        assert chave.tipo == TipoChavePix.CPF
        assert chave.valor == "52998224725"

    def test_criar_chave_email(self):
        chave = ChavePix.criar_email("teste@email.com")
        assert chave.tipo == TipoChavePix.EMAIL
        assert chave.valor == "teste@email.com"

    def test_criar_chave_telefone(self):
        chave = ChavePix.criar_telefone("11999998888")
        assert chave.tipo == TipoChavePix.TELEFONE
        assert "+55" in chave.valor

    def test_criar_chave_aleatoria(self):
        chave = ChavePix.criar_aleatoria("a1b2c3d4-e5f6-7890-abcd-ef1234567890")
        assert chave.tipo == TipoChavePix.ALEATORIA

    def test_email_invalido(self):
        with pytest.raises(ValueError, match="Formato inválido"):
            ChavePix(valor="email_invalido", tipo=TipoChavePix.EMAIL)

    def test_igualdade_chaves(self):
        chave1 = ChavePix.criar_email("teste@email.com")
        chave2 = ChavePix.criar_email("teste@email.com")
        assert chave1 == chave2
