class DomainException(Exception):
    """Exceção base para erros de domínio."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


# === Exceções de Conta ===


class ContaException(DomainException):
    """Exceção base para erros relacionados à conta."""

    pass


class ContaBloqueadaException(ContaException):
    """Exceção quando a conta está bloqueada."""

    pass


class ContaEncerradaException(ContaException):
    """Exceção quando a conta está encerrada."""

    pass


class ContaNaoEncontradaException(ContaException):
    """Exceção quando a conta não é encontrada."""

    pass


class SaldoInsuficienteException(ContaException):
    """Exceção quando não há saldo suficiente."""

    pass


class LimiteDiarioExcedidoException(ContaException):
    """Exceção quando o limite diário de PIX é excedido."""

    pass


# === Exceções de Transação ===


class TransacaoException(DomainException):
    """Exceção base para erros relacionados à transação."""

    pass


class TransacaoNaoEncontradaException(TransacaoException):
    """Exceção quando a transação não é encontrada."""

    pass


class TransacaoJaProcessadaException(TransacaoException):
    """Exceção quando a transação já foi processada."""

    pass


class EstornoNaoPermitidoException(TransacaoException):
    """Exceção quando o estorno não é permitido."""

    pass


# === Exceções de Chave PIX ===


class ChavePixException(DomainException):
    """Exceção base para erros relacionados à chave PIX."""

    pass


class ChavePixNaoEncontradaException(ChavePixException):
    """Exceção quando a chave PIX não é encontrada."""

    pass


class ChavePixInvalidaException(ChavePixException):
    """Exceção quando a chave PIX é inválida."""

    pass


# === Exceções de Antifraude ===


class AntiFraudeException(DomainException):
    """Exceção base para erros de antifraude."""

    pass


class TransacaoSuspeitaException(AntiFraudeException):
    """Exceção quando a transação é considerada suspeita."""

    pass
