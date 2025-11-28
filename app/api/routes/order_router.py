from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from app.schemas.order_schema import OrderCreate, OrderOut, OrderUpdate
from app.services.order_service import OrderService
from app.api.deps import get_order_service # Importa a dependência que inclui o EventPublisher

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, service: OrderService = Depends(get_order_service)):
    """
    Cria um novo pedido de bolo.
    Após a criação bem-sucedida, um evento 'pedido.criado' é publicado no broker.
    """
    try:
        order = service.create_order(payload)
    except ValueError as ex:
        # Captura erro de Foreign Key (client_id inexistente) ou validação
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ex))
    return order

@router.get("", response_model=List[OrderOut])
def list_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    client_id: Optional[int] = Query(None, description="Filtro opcional pelo ID do cliente."),
    service: OrderService = Depends(get_order_service),
):
    """Lista todos os pedidos ativos, com filtro opcional por cliente."""
    return list(service.list_orders(skip=skip, limit=limit, client_id=client_id))

@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, service: OrderService = Depends(get_order_service)):
    """Obtém um pedido pelo ID."""
    order = service.get_order(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order

@router.patch("/{order_id}", response_model=OrderOut)
def update_order(order_id: int, payload: OrderUpdate, service: OrderService = Depends(get_order_service)):
    """Atualiza dados de um pedido."""
    order = service.update_order(order_id, payload)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order

@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: int, service: OrderService = Depends(get_order_service)):
    """Exclusão lógica (soft delete) de um pedido."""
    ok = service.delete_order(order_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found or already deleted")
    return None