from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

# --- Base ---
class ClientBase(BaseModel):
    """Esquema base para Clientes."""
    name: str = Field(..., min_length=2, max_length=120, examples=["Ana Maria"])
    email: EmailStr = Field(..., examples=["anamaria@exemplo.com"])
    phone: Optional[str] = Field(None, examples=["(11) 98765-4321"])
    address: Optional[str] = Field(None, examples=["Rua dos Bolos, 123"])

# --- Entrada (POST /clients) ---
class ClientCreate(ClientBase):
    """Esquema de entrada obrigatório para criação de um Cliente."""
    pass

# --- Atualização (PUT/PATCH /clients/{id}) ---
class ClientUpdate(BaseModel):
    """Esquema para atualização de Cliente (campos opcionais)."""
    name: Optional[str] = Field(None, min_length=2, max_length=120)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    is_active: Optional[bool] = None # Permite reativar o cliente (soft delete)

# --- Saída (GET /clients) ---
class ClientOut(ClientBase):
    """Esquema de saída completo para o Cliente, incluindo IDs e Timestamps."""
    id: int = Field(..., examples=[1])
    is_active: bool
    created_at: datetime
    updated_at: datetime

    # Necessário para que o Pydantic leia atributos de objetos ORM do SQLAlchemy
    model_config = {"from_attributes": True}