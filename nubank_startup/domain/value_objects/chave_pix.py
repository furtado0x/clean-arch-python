import re
from enum import Enum

from pydantic import BaseModel, ConfigDict, field_validator, model_validator


class TipoChavePix(str, Enum):
    CPF = "cpf"
    EMAIL = "email"
    TELEFONE = "telefone"
    ALEATORIA = "aleatoria"


class ChavePix(BaseModel):
    """Value Object que representa uma chave PIX."""

    model_config = ConfigDict(frozen=True)

    valor: str
    tipo: TipoChavePix

    @model_validator(mode="after")
    def validar_formato(self) -> "ChavePix":
        validadores = {
            TipoChavePix.CPF: self._validar_cpf,
            TipoChavePix.EMAIL: self._validar_email,
            TipoChavePix.TELEFONE: self._validar_telefone,
            TipoChavePix.ALEATORIA: self._validar_aleatoria,
        }

        validador = validadores.get(self.tipo)
        if validador and not validador(self.valor):
            raise ValueError(f"Formato inválido para chave do tipo {self.tipo.value}")

        return self

    @staticmethod
    def _validar_cpf(valor: str) -> bool:
        numeros = re.sub(r"\D", "", valor)
        if len(numeros) != 11:
            return False

        # Rejeita CPFs com todos os dígitos iguais
        if len(set(numeros)) == 1:
            return False

        # Calcula primeiro dígito verificador
        soma = sum(int(numeros[i]) * (10 - i) for i in range(9))
        resto = soma % 11
        digito1 = 0 if resto < 2 else 11 - resto

        if int(numeros[9]) != digito1:
            return False

        # Calcula segundo dígito verificador
        soma = sum(int(numeros[i]) * (11 - i) for i in range(10))
        resto = soma % 11
        digito2 = 0 if resto < 2 else 11 - resto

        return int(numeros[10]) == digito2

    @staticmethod
    def _validar_email(valor: str) -> bool:
        padrao = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(padrao, valor))

    @staticmethod
    def _validar_telefone(valor: str) -> bool:
        # Aceita formato +55XXXXXXXXXXX (13 dígitos) ou XXXXXXXXXXX (10-11 dígitos)
        numeros = re.sub(r"\D", "", valor)
        if valor.startswith("+55"):
            return len(numeros) in (12, 13)  # +55 + 10 ou 11 dígitos
        return len(numeros) in (10, 11)

    @staticmethod
    def _validar_aleatoria(valor: str) -> bool:
        padrao = r"^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$"
        return bool(re.match(padrao, valor.lower()))

    @classmethod
    def criar_cpf(cls, cpf: str) -> "ChavePix":
        numeros = re.sub(r"\D", "", cpf)
        return cls(valor=numeros, tipo=TipoChavePix.CPF)

    @classmethod
    def criar_email(cls, email: str) -> "ChavePix":
        return cls(valor=email.lower(), tipo=TipoChavePix.EMAIL)

    @classmethod
    def criar_telefone(cls, telefone: str) -> "ChavePix":
        numeros = re.sub(r"\D", "", telefone)
        return cls(valor=f"+55{numeros}", tipo=TipoChavePix.TELEFONE)

    @classmethod
    def criar_aleatoria(cls, chave: str) -> "ChavePix":
        return cls(valor=chave.lower(), tipo=TipoChavePix.ALEATORIA)

    def __str__(self) -> str:
        return self.valor

    def __eq__(self, outro: object) -> bool:
        if isinstance(outro, ChavePix):
            return self.valor == outro.valor and self.tipo == outro.tipo
        return False

    def __hash__(self) -> int:
        return hash((self.valor, self.tipo))
