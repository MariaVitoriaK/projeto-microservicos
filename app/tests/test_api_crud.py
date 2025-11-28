from fastapi.testclient import TestClient
from typing import Dict, Any
import pytest

# Dados de teste
CLIENT_CREATE_PAYLOAD = {
    "name": "Cliente de Teste",
    "email": "teste.unitario@cake.com",
    "phone": "(11) 98765-4321",
    "address": "Av. Teste, 123"
}

ORDER_CREATE_PAYLOAD = {
    "client_id": 999, # Temporário, será ajustado
    "cake_flavor": "Chocolate Supremo",
    "cake_size_cm": 20,
    "total_price": 99.99,
    "frosting": "Ganache Escuro",
    "special_instructions": "Sem glúten"
}

# ===================================================
# Testes de Clientes (CRUD)
# ===================================================

def test_client_crud_flow(client: TestClient):
    """Testa o fluxo completo de CRUD para a rota /clients."""
    
    # POST (Criação)
    r_post = client.post("/clients", json=CLIENT_CREATE_PAYLOAD)
    assert r_post.status_code == 201
    client_out = r_post.json()
    client_id = client_out["id"]
    assert client_out["email"] == CLIENT_CREATE_PAYLOAD["email"]
    assert "created_at" in client_out

    # GET por ID (Leitura)
    r_get = client.get(f"/clients/{client_id}")
    assert r_get.status_code == 200
    assert r_get.json()["name"] == CLIENT_CREATE_PAYLOAD["name"]
    
    # GET (Listagem)
    r_list = client.get("/clients")
    assert r_list.status_code == 200
    assert isinstance(r_list.json(), list)
    assert len(r_list.json()) >= 1 # Pelo menos o que acabamos de criar

    # PATCH (Atualização)
    update_data = {"name": "Cliente de Teste Atualizado", "phone": "(11) 99887-7665"}
    r_patch = client.patch(f"/clients/{client_id}", json=update_data)
    assert r_patch.status_code == 200
    assert r_patch.json()["name"] == "Cliente de Teste Atualizado"
    assert r_patch.json()["phone"] == "(11) 99887-7665"
    
    # GET ID Inexistente
    r_get_404 = client.get("/clients/999999")
    assert r_get_404.status_code == 404
    
    # DELETE (Exclusão Lógica)
    r_delete = client.delete(f"/clients/{client_id}")
    assert r_delete.status_code == 204
    
    # GET após DELETE (Deve retornar 404, pois o repositório só busca ativos)
    r_get_deleted = client.get(f"/clients/{client_id}")
    assert r_get_deleted.status_code == 404

# ===================================================
# Testes de Pedidos (CRUD)
# ===================================================

@pytest.fixture
def setup_client(client: TestClient) -> int:
    """Fixture para garantir que um cliente exista para criar pedidos."""
    r_client = client.post("/clients", json=CLIENT_CREATE_PAYLOAD)
    assert r_client.status_code == 201
    return r_client.json()["id"]

def test_order_crud_flow(client: TestClient, setup_client: int):
    """Testa o fluxo completo de CRUD para a rota /orders."""
    
    client_id = setup_client
    order_payload = ORDER_CREATE_PAYLOAD.copy()
    order_payload["client_id"] = client_id
    
    # POST (Criação)
    r_post = client.post("/orders", json=order_payload)
    assert r_post.status_code == 201
    order_out = r_post.json()
    order_id = order_out["id"]
    assert order_out["client_id"] == client_id
    assert order_out["status"] == "PENDING"
    
    # GET por ID (Leitura)
    r_get = client.get(f"/orders/{order_id}")
    assert r_get.status_code == 200
    assert r_get.json()["cake_flavor"] == order_payload["cake_flavor"]

    # GET (Listagem com filtro)
    r_list = client.get(f"/orders?client_id={client_id}")
    assert r_list.status_code == 200
    assert isinstance(r_list.json(), list)
    assert len(r_list.json()) == 1
    
    # PATCH (Atualização)
    update_data = {"status": "DELIVERED", "frosting": "Ganache Cremoso"}
    r_patch = client.patch(f"/orders/{order_id}", json=update_data)
    assert r_patch.status_code == 200
    assert r_patch.json()["status"] == "DELIVERED"
    assert r_patch.json()["frosting"] == "Ganache Cremoso"

    # GET ID Inexistente
    r_get_404 = client.get("/orders/999999")
    assert r_get_404.status_code == 404

    # DELETE (Exclusão Lógica)
    r_delete = client.delete(f"/orders/{order_id}")
    assert r_delete.status_code == 204
    
    # GET após DELETE (Deve retornar 404)
    r_get_deleted = client.get(f"/orders/{order_id}")
    assert r_get_deleted.status_code == 404