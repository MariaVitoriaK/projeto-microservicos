from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List
from app.schemas.client_schema import ClientCreate, ClientOut, ClientUpdate
from app.services.client_service import ClientService
from app.api.deps import get_client_service # Importa a nova dependência

router = APIRouter(prefix="/clients", tags=["Clients"])

@router.post("", response_model=ClientOut, status_code=status.HTTP_201_CREATED)
def create_client(payload: ClientCreate, service: ClientService = Depends(get_client_service)):
    """Cria um novo cliente."""
    try:
        client = service.create_client(payload)
    except ValueError as ex:
        # Captura erros de email duplicado ou falha de integridade
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ex))
    return client

@router.get("", response_model=List[ClientOut])
def list_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: ClientService = Depends(get_client_service),
):
    """Lista todos os clientes ativos com paginação."""
    return list(service.list_clients(skip=skip, limit=limit))

@router.get("/{client_id}", response_model=ClientOut)
def get_client(client_id: int, service: ClientService = Depends(get_client_service)):
    """Obtém um cliente pelo ID."""
    client = service.get_client(client_id)
    if not client:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")
    return client

@router.patch("/{client_id}", response_model=ClientOut)
def update_client(client_id: int, payload: ClientUpdate, service: ClientService = Depends(get_client_service)):
    """Atualiza dados de um cliente."""
    client = service.update_client(client_id, payload)
    if not client:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")
    return client

@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: int, service: ClientService = Depends(get_client_service)):
    """Exclusão lógica (soft delete) de um cliente."""
    ok = service.delete_client(client_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found or already deleted")
    return None