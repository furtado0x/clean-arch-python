import re

from pydantic import BaseModel, ConfigDict, field_validator


class CPF(BaseModel):
    """Value Object que representa um CPF válido."""

    model_config = ConfigDict(frozen=True)

    numero: str

    @field_validator("numero", mode="before")
    @classmethod
    def validar_e_limpar(cls, v: str) -> str:
        numeros = re.sub(r"\D", "", v)

        if len(numeros) != 11:
            raise ValueError("CPF deve ter 11 dígitos")

        if numeros == numeros[0] * 11:
            raise ValueError("CPF inválido")

        if not cls._validar_digitos(numeros):
            raise ValueError("CPF inválido")

        return numeros

    @staticmethod
    def _validar_digitos(cpf: str) -> bool:
        def calcular_digito(cpf_parcial: str, peso_inicial: int) -> int:
            soma = sum(int(d) * p for d, p in zip(cpf_parcial, range(peso_inicial, 1, -1)))
            resto = soma % 11
            return 0 if resto < 2 else 11 - resto

        primeiro_digito = calcular_digito(cpf[:9], 10)
        segundo_digito = calcular_digito(cpf[:10], 11)

        return cpf[-2:] == f"{primeiro_digito}{segundo_digito}"

    def formatado(self) -> str:
        return f"{self.numero[:3]}.{self.numero[3:6]}.{self.numero[6:9]}-{self.numero[9:]}"

    def __str__(self) -> str:
        return self.formatado()

    def __eq__(self, outro: object) -> bool:
        if isinstance(outro, CPF):
            return self.numero == outro.numero
        return False

    def __hash__(self) -> int:
        return hash(self.numero)
