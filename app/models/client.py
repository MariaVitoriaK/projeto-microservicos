from datetime import datetime
from typing import List

from sqlalchemy import String, DateTime, Boolean, Integer, orm # Importei 'orm' para usar @orm.reconstructor
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base # Importação do Base
from app.models.order import Order # Importação do modelo Order para o relacionamento

# ===================================================
# Mapeamento do Modelo: Client (Cliente)
# ===================================================

class Client(Base):
    """Modelo de Cliente para o SQLAlchemy."""
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    phone: Mapped[str] = mapped_column(String(20), default="")
    address: Mapped[str] = mapped_column(String(255), default="")

    # Datas
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Soft Delete
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # CORREÇÃO: Propriedade para satisfazer o Schema de Resposta Pydantic
    # O Pydantic espera 'is_active', que é o inverso de 'is_deleted'.
    @orm.reconstructor
    def init_on_load(self):
        """Inicializa a propriedade 'is_active' após o carregamento do DB."""
        self.is_active = not self.is_deleted

    # Essa propriedade é acessada pelo Pydantic durante a serialização da resposta
    is_active: bool = True 

    # Relacionamento de volta para Pedidos (CORREÇÃO APLICADA AQUI)
    # Define a propriedade 'orders' que mapeia para o modelo Order
    # O 'back_populates="client"' aponta para o relacionamento definido no modelo Order
    orders: Mapped[List["Order"]] = relationship(
        "Order", 
        back_populates="client", 
        lazy="joined" # Carrega os pedidos junto com o cliente
    )