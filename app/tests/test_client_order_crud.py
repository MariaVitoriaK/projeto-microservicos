from fastapi.testclient import TestClient
import pytest

# Dados de teste
CLIENT_DATA = {
    "name": "João Confeiteiro",
    "email": "joao@cake.com",
    "phone": "(11) 90000-0000",
    "address": "Rua do Doce, 100"
}

ORDER_DATA = {
    "client_id": 1, # Será ajustado após a criação do cliente
    "cake_flavor": "Baunilha com Limão",
    "cake_size_cm": 25,
    "total_price": 125.50,
    "frosting": "Chantilly de Menta",
    "special_instructions": "Entregar até as 14h."
}

def test_client_order_integration_flow(client: TestClient):
    """
    Testa o fluxo completo de CRUD e a integração Cliente -> Pedido.
    """
    # 1. Tentar criar Pedido sem Cliente (Deve falhar)
    r_fail = client.post("/orders", json=ORDER_DATA)
    assert r_fail.status_code == 400
    assert "Falha na persistência do Pedido" in r_fail.json()["detail"]

    # 2. Criar Cliente
    r_client_post = client.post("/clients", json=CLIENT_DATA)
    assert r_client_post.status_code == 201
    client_out = r_client_post.json()
    client_id = client_out["id"]
    assert client_out["email"] == CLIENT_DATA["email"]

    # 3. Obter Cliente (Verificação GET)
    r_client_get = client.get(f"/clients/{client_id}")
    assert r_client_get.status_code == 200
    assert r_client_get.json()["name"] == CLIENT_DATA["name"]

    # 4. Criar Pedido (Agora deve funcionar)
    order_data_with_id = ORDER_DATA.copy()
    order_data_with_id["client_id"] = client_id
    
    r_order_post = client.post("/orders", json=order_data_with_id)
    assert r_order_post.status_code == 201
    order_out = r_order_post.json()
    order_id = order_out["id"]
    assert order_out["client_id"] == client_id
    assert order_out["status"] == "PENDING" # Status padrão

    # 5. Listar Pedidos (Verificação LIST)
    r_order_list = client.get(f"/orders?client_id={client_id}")
    assert r_order_list.status_code == 200
    assert len(r_order_list.json()) == 1
    assert r_order_list.json()[0]["cake_flavor"] == ORDER_DATA["cake_flavor"]

    # 6. Atualizar Pedido (Verificação PATCH)
    update_payload = {"status": "CONFIRMED", "total_price": 150.00}
    r_order_patch = client.patch(f"/orders/{order_id}", json=update_payload)
    assert r_order_patch.status_code == 200
    assert r_order_patch.json()["status"] == "CONFIRMED"
    assert r_order_patch.json()["total_price"] == 150.00

    # 7. Excluir Logicamente o Cliente (Soft Delete)
    r_client_delete = client.delete(f"/clients/{client_id}")
    assert r_client_delete.status_code == 204
    
    # 8. Tentar obter Cliente excluído (Deve falhar ou mostrar inativo dependendo do repositório, mas rota GET só mostra ativo)
    r_client_get_deleted = client.get(f"/clients/{client_id}")
    assert r_client_get_deleted.status_code == 404

    # 9. Excluir Logicamente o Pedido
    r_order_delete = client.delete(f"/orders/{order_id}")
    assert r_order_delete.status_code == 204
    
    r_order_get_deleted = client.get(f"/orders/{order_id}")
    assert r_order_get_deleted.status_code == 404