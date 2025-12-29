from decimal import Decimal
from pydantic import BaseModel, ConfigDict, field_validator


class Dinheiro(BaseModel):
    """Value Object que representa um valor monetário."""

    model_config = ConfigDict(frozen=True)

    valor: Decimal

    @field_validator("valor", mode="before")
    @classmethod
    def converter_para_decimal(cls, v: Decimal | int | float | str) -> Decimal:
        if isinstance(v, Decimal):
            return v.quantize(Decimal("0.01"))
        return Decimal(str(v)).quantize(Decimal("0.01"))

    def __add__(self, outro: "Dinheiro") -> "Dinheiro":
        return Dinheiro(valor=self.valor + outro.valor)

    def __sub__(self, outro: "Dinheiro") -> "Dinheiro":
        return Dinheiro(valor=self.valor - outro.valor)

    def __gt__(self, outro: "Dinheiro") -> bool:
        return self.valor > outro.valor

    def __ge__(self, outro: "Dinheiro") -> bool:
        return self.valor >= outro.valor

    def __lt__(self, outro: "Dinheiro") -> bool:
        return self.valor < outro.valor

    def __le__(self, outro: "Dinheiro") -> bool:
        return self.valor <= outro.valor

    def eh_positivo(self) -> bool:
        return self.valor > Decimal("0")

    def eh_zero(self) -> bool:
        return self.valor == Decimal("0")

    def eh_suficiente_para(self, outro: "Dinheiro") -> bool:
        return self.valor >= outro.valor

    @classmethod
    def zero(cls) -> "Dinheiro":
        return cls(valor=Decimal("0"))

    def __str__(self) -> str:
        return f"R$ {self.valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
