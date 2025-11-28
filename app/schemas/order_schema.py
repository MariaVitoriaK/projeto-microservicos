from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

# --- Base ---
class OrderBase(BaseModel):
    """Esquema base para Pedidos (Bolos)."""
    client_id: int = Field(..., examples=[1], description="ID do cliente que fez o pedido.")
    cake_flavor: str = Field(..., examples=["Chocolate Belga"], max_length=100)
    cake_size_cm: int = Field(..., examples=[20], ge=10, description="Tamanho do bolo em centímetros (diâmetro).")
    total_price: float = Field(..., examples=[89.90], gt=0)
    frosting: Optional[str] = Field(None, examples=["Ganache de Morango"], max_length=100)
    special_instructions: Optional[str] = Field(None, examples=["Desenhar uma estrela."], max_length=500)

# --- Entrada (POST /orders) ---
class OrderCreate(OrderBase):
    """Esquema de entrada obrigatório para criação de um Pedido."""
    pass

# --- Atualização (PUT/PATCH /orders/{id}) ---
class OrderUpdate(BaseModel):
    """Esquema para atualização de Pedido (campos opcionais)."""
    cake_flavor: Optional[str] = None
    cake_size_cm: Optional[int] = Field(None, ge=10)
    total_price: Optional[float] = Field(None, gt=0)
    frosting: Optional[str] = None
    special_instructions: Optional[str] = None
    status: Optional[str] = Field(None, examples=["CONFIRMED", "DELIVERED"])
    is_active: Optional[bool] = None

# --- Saída (GET /orders) ---
class OrderOut(OrderBase):
    """Esquema de saída completo para o Pedido, incluindo IDs e Timestamps."""
    id: int = Field(..., examples=[5])
    status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}