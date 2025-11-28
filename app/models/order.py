from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, String, Integer, Float, DateTime, Boolean, orm # <-- CORREÇÃO: Boolean e outros tipos
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base # Importação do Base

# ===================================================
# Mapeamento do Modelo: Order (Pedido)
# ===================================================

class Order(Base):
    """Modelo de Pedido para o SQLAlchemy."""
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Chave Estrangeira para o Cliente
    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE"), # Se o cliente for deletado, o pedido vai junto
        nullable=False
    )

    # Detalhes do Bolo
    cake_flavor: Mapped[str] = mapped_column(String(100), nullable=False)
    cake_size_cm: Mapped[float] = mapped_column(Float, nullable=False)
    frosting: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    special_instructions: Mapped[str] = mapped_column(String(500), default="")
    total_price: Mapped[float] = mapped_column(Float, nullable=False)

    # Status e Datas
    status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False) # Ex: PENDING, CONFIRMED, DELIVERED
    
    # Datas de registro e atualização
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

    # Relacionamento de volta para o Cliente (opcional)
    client = relationship("Client", back_populates="orders")