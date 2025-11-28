from typing import Sequence, Optional
from sqlalchemy.orm import Session
from app.models.order import Order # Importa o modelo de Pedido
from app.repositories.base import OrderRepositoryProtocol # Importa o Protocolo
from sqlalchemy.exc import IntegrityError

class OrderRepository(OrderRepositoryProtocol):
    """
    Repositório de dados para a entidade Pedido, implementando operações CRUD.
    """
    def __init__(self, db: Session):
        self.db = db

    def create(self, *, client_id: int, cake_flavor: str, cake_size_cm: int, total_price: float, frosting: Optional[str] = None, special_instructions: Optional[str] = None) -> Order:
        order = Order(
            client_id=client_id,
            cake_flavor=cake_flavor,
            cake_size_cm=cake_size_cm,
            total_price=total_price,
            frosting=frosting,
            special_instructions=special_instructions,
            status="PENDING" # Status inicial
        )
        self.db.add(order)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            # Erro de integridade pode ser Foreign Key inválida (client_id não existe)
            raise ValueError(f"Erro ao criar Pedido. Certifique-se que o Cliente (ID: {client_id}) existe.")
        self.db.refresh(order)
        return order

    def get_by_id(self, order_id: int) -> Optional[Order]:
        return self.db.query(Order).filter(Order.id == order_id, Order.is_deleted == False).first()

    def list(self, *, skip: int = 0, limit: int = 100, client_id: Optional[int] = None) -> Sequence[Order]:
        query = self.db.query(Order).filter(Order.is_deleted == False).order_by(Order.id)
        
        # Filtro opcional por client_id
        if client_id is not None:
            query = query.filter(Order.client_id == client_id)
            
        return query.offset(skip).limit(limit).all()

    def update(self, order_id: int, *, cake_flavor: Optional[str] = None, cake_size_cm: Optional[int] = None, total_price: Optional[float] = None, frosting: Optional[str] = None, special_instructions: Optional[str] = None, status: Optional[str] = None, is_active: Optional[bool] = None) -> Optional[Order]:
        order = self.db.get(Order, order_id)
        if not order:
            return None

        # Aplica as atualizações
        if cake_flavor is not None:
            order.cake_flavor = cake_flavor
        if cake_size_cm is not None:
            order.cake_size_cm = cake_size_cm
        if total_price is not None:
            order.total_price = total_price
        if frosting is not None:
            order.frosting = frosting
        if special_instructions is not None:
            order.special_instructions = special_instructions
        if status is not None:
            order.status = status
        if is_active is not None:
            order.is_active = is_active
            
        self.db.commit()
        self.db.refresh(order)
        return order

    def soft_delete(self, order_id: int) -> bool:
        """Realiza o soft delete (exclusão lógica)."""
        order = self.db.get(Order, order_id)
        if not order or order.is_deleted:
            return False
        
        order.is_deleted = True # Marca como deletado
        self.db.commit()
        return True