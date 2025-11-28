from fastapi import Depends
from sqlalchemy.orm import Session
from app.db.session import get_db

# Repositórios
from app.repositories.client_repository import ClientRepository
from app.repositories.order_repository import OrderRepository

# Serviços
from app.services.client_service import ClientService
from app.services.order_service import OrderService

# Mensageria
from app.messaging.publisher import EventPublisher
from app.core.config import settings # Para obter a BROKER_URL

# --- Componentes de Mensageria ---
# Instancia o Event Publisher uma única vez para ser reutilizado
def get_event_publisher() -> EventPublisher:
    """Retorna uma instância singleton do Publicador de Eventos."""
    return EventPublisher(settings.BROKER_URL)


# --- Dependências para Client ---
def get_client_service(db: Session = Depends(get_db)) -> ClientService:
    """Injeta o Repositório e retorna o Serviço de Cliente."""
    repo = ClientRepository(db)
    return ClientService(repo)


# --- Dependências para Order ---
def get_order_service(
    db: Session = Depends(get_db), 
    publisher: EventPublisher = Depends(get_event_publisher)
) -> OrderService:
    """
    Injeta o Repositório e o Publicador de Eventos e retorna o Serviço de Pedido.
    """
    repo = OrderRepository(db)
    return OrderService(repo, publisher)