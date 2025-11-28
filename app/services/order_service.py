from typing import Sequence, Optional
from app.repositories.order_repository import OrderRepository
from app.schemas.order_schema import OrderCreate, OrderUpdate
from app.models.order import Order
from app.messaging.publisher import EventPublisher, ORDER_EVENTS_EXCHANGE # Importa o publicador
from sqlalchemy.exc import IntegrityError

# Define o tipo de evento
EVENT_TYPE_ORDER_CREATED = "pedido.criado"

class OrderService:
    """
    Camada de Serviço para a entidade Pedido.
    Responsável por regras de negócio e a INTEGRAÇÃO com o Publicador de Eventos.
    """
    def __init__(self, repo: OrderRepository, publisher: EventPublisher):
        self.repo = repo
        self.publisher = publisher

    def create_order(self, data: OrderCreate) -> Order:
        """
        Cria um novo pedido e, em caso de sucesso, publica o evento de domínio.
        """
        # 1. Tenta persistir o pedido
        try:
            new_order = self.repo.create(
                client_id=data.client_id,
                cake_flavor=data.cake_flavor,
                cake_size_cm=data.cake_size_cm,
                total_price=data.total_price,
                frosting=data.frosting,
                special_instructions=data.special_instructions,
            )
        except ValueError as e:
            # Captura erro de Foreign Key (cliente_id inválido) ou outro erro de integridade
            raise ValueError(f"Falha na persistência do Pedido: {e}")

        # 2. Publica o evento de domínio (Requisito 2.2 - Mensageria)
        # O payload deve ser o mínimo necessário para outros serviços reagirem.
        event_payload = {
            "orderId": new_order.id,
            "clientId": new_order.client_id,
            "cakeFlavor": new_order.cake_flavor,
            "totalPrice": new_order.total_price,
            "status": new_order.status
        }
        self.publisher.publish_event(EVENT_TYPE_ORDER_CREATED, event_payload)

        return new_order

    def list_orders(self, *, skip: int = 0, limit: int = 100, client_id: Optional[int] = None) -> Sequence[Order]:
        """Lista pedidos ativos, com filtros opcionais e paginação."""
        return self.repo.list(skip=skip, limit=limit, client_id=client_id)

    def get_order(self, order_id: int) -> Optional[Order]:
        """Obtém um pedido pelo ID."""
        return self.repo.get_by_id(order_id)

    def update_order(self, order_id: int, data: OrderUpdate) -> Optional[Order]:
        """Atualiza dados do pedido. Publicação de evento de 'atualizado' pode ser implementada aqui."""
        update_data = data.model_dump(exclude_none=True)
        
        updated_order = self.repo.update(order_id, **update_data)
        
        # Opcional: Publicar evento 'pedido.atualizado'
        if updated_order:
             # self.publisher.publish_event("pedido.atualizado", {"orderId": order_id, "newStatus": updated_order.status})
             pass
             
        return updated_order


    def delete_order(self, order_id: int) -> bool:
        """Exclusão lógica (soft delete) do pedido."""
        return self.repo.soft_delete(order_id)