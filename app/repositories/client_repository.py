from typing import Sequence, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.client import Client # Importa o novo modelo
from app.repositories.base import ClientRepositoryProtocol # Importa o Protocolo
from datetime import date

class ClientRepository(ClientRepositoryProtocol):
    """
    Repositório de dados para a entidade Cliente, implementando operações CRUD.
    """
    def __init__(self, db: Session):
        self.db = db

    def create(self, *, name: str, email: str, phone: Optional[str], address: Optional[str]) -> Client:
        client = Client(name=name, email=email, phone=phone, address=address)
        self.db.add(client)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            # Erro de integridade geralmente é email duplicado (unique=True)
            raise ValueError(f"Email '{email}' já cadastrado ou erro de integridade.")
        self.db.refresh(client)
        return client

    def get_by_id(self, client_id: int) -> Optional[Client]:
        return self.db.query(Client).filter(Client.id == client_id, Client.is_deleted == False).first()

    def get_by_email(self, email: str) -> Optional[Client]:
        return self.db.query(Client).filter(Client.email == email, Client.is_deleted == False).first()

    def list(self, *, skip: int = 0, limit: int = 100) -> Sequence[Client]:
        # Lista apenas clientes ativos
        return self.db.query(Client).filter(Client.is_deleted == False).order_by(Client.id).offset(skip).limit(limit).all()

    def update(self, client_id: int, *, name: Optional[str] = None, email: Optional[str] = None, phone: Optional[str] = None, address: Optional[str] = None, is_active: Optional[bool] = None) -> Optional[Client]:
        client = self.db.get(Client, client_id)
        if not client:
            return None

        # Aplica as atualizações
        if name is not None:
            client.name = name
        if email is not None:
            client.email = email
        if phone is not None:
            client.phone = phone
        if address is not None:
            client.address = address
        if is_active is not None:
            client.is_deleted = not is_active
            
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ValueError(f"Email '{email}' já cadastrado ou erro de integridade.")
            
        self.db.refresh(client)
        return client

    def soft_delete(self, client_id: int) -> bool:
        """Realiza o soft delete (exclusão lógica)."""
        client = self.db.get(Client, client_id)
        if not client or client.is_deleted:
            return False
        
        client.is_deleted = True # Marca como deletado
        self.db.commit()
        return True