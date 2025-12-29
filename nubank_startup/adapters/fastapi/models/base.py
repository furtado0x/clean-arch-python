import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    """Base para todos os models SQLAlchemy."""

    pass


def get_database_url() -> str:
    """
    Retorna a URL do banco de dados PostgreSQL.

    Prioridade:
    1. Variável de ambiente DATABASE_URL
    2. Construir a partir de variáveis individuais (POSTGRES_*)
    """
    # Tenta URL completa
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    # Constrói a partir de variáveis individuais
    postgres_user = os.getenv("POSTGRES_USER", "nubank")
    postgres_password = os.getenv("POSTGRES_PASSWORD", "nubank123")
    postgres_host = os.getenv("POSTGRES_HOST", "localhost")
    postgres_port = os.getenv("POSTGRES_PORT", "5432")
    postgres_db = os.getenv("POSTGRES_DB", "nubank_startup")

    return f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"


DATABASE_URL = get_database_url()

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Dependency para obter sessão do banco."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Cria todas as tabelas no banco."""
    Base.metadata.create_all(bind=engine)
