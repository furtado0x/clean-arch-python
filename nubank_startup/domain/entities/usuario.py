from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr

from nubank_startup.domain.value_objects import CPF, ChavePix


class Usuario(BaseModel):
    """Entidade que representa um usuário do banco."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nome: str
    cpf: CPF
    email: EmailStr
    chaves_pix: list[ChavePix] = []

    def adicionar_chave_pix(self, chave: ChavePix) -> None:
        if len(self.chaves_pix) >= 5:
            raise ValueError("Limite máximo de 5 chaves PIX atingido")

        if chave in self.chaves_pix:
            raise ValueError("Chave PIX já cadastrada")

        self.chaves_pix.append(chave)

    def remover_chave_pix(self, chave: ChavePix) -> None:
        if chave not in self.chaves_pix:
            raise ValueError("Chave PIX não encontrada")

        self.chaves_pix.remove(chave)

    def possui_chave(self, chave: ChavePix) -> bool:
        return chave in self.chaves_pix

    def __eq__(self, outro: object) -> bool:
        if isinstance(outro, Usuario):
            return self.id == outro.id
        return False

    def __hash__(self) -> int:
        return hash(self.id)
