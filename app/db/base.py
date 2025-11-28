from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Engine

class Base(DeclarativeBase):
    pass

def init_models(engine: Engine):
    """
    Importa todos os modelos de dados e cria as tabelas no banco de dados.
    """
    # Importação dos modelos para que o SQLAlchemy os reconheça
    from app.models.client import Client  # noqa: F401
    from app.models.order import Order    # noqa: F401
    
    # Cria todas as tabelas definidas na Base (Client e Order)
    Base.metadata.create_all(bind=engine)