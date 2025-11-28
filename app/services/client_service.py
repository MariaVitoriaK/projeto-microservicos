from typing import Sequence, Optional
from app.repositories.client_repository import ClientRepository
from app.schemas.client_schema import ClientCreate, ClientUpdate
from app.models.client import Client
from sqlalchemy.exc import IntegrityError

class ClientService:
    """
    Camada de Serviço para a entidade Cliente.
    Responsável por regras de negócio e intermediação entre Controllers e Repositórios.
    """
    def __init__(self, repo: ClientRepository):
        self.repo = repo

    def create_client(self, data: ClientCreate) -> Client:
        """Cria um novo cliente, garantindo que o email seja único."""
        try:
            return self.repo.create(
                name=data.name, 
                email=data.email, 
                phone=data.phone, 
                address=data.address
            )
        except ValueError as e: # Captura o erro de IntegrityError/ValueError do repositório
            raise ValueError(f"Não foi possível criar o cliente: {e}")

    def list_clients(self, *, skip: int = 0, limit: int = 100) -> Sequence[Client]:
        """Lista clientes ativos, com paginação."""
        return self.repo.list(skip=skip, limit=limit)

    def get_client(self, client_id: int) -> Optional[Client]:
        """Obtém um cliente pelo ID."""
        return self.repo.get_by_id(client_id)

    def update_client(self, client_id: int, data: ClientUpdate) -> Optional[Client]:
        """Atualiza dados do cliente."""
        # Usa dict() para obter apenas campos preenchidos do Pydantic (data.dict(exclude_unset=True) no FastAPI)
        update_data = data.model_dump(exclude_none=True)
        
        try:
            return self.repo.update(client_id, **update_data)
        except ValueError as e:
            raise ValueError(f"Não foi possível atualizar o cliente: {e}")


    def delete_client(self, client_id: int) -> bool:
        """Exclusão lógica (soft delete) do cliente."""
        return self.repo.soft_delete(client_id)