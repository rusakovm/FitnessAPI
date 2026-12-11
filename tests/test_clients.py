def test_duplicate_client(test_client):
    client_data = {
        "name": "Максим",
        "phone": "79991234567"
    }
    response = test_client.post(
        "/clients",
        json=client_data
    )
    
    assert response.status_code == 201

    data = response.json()

    assert data["name"] == client_data["name"]
    assert data["phone"] == client_data["phone"]
    assert data["id"] > 0
    response = test_client.post(
        "/clients",
        json=client_data
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Клиент с таким телефоном уже существует"
    )

def test_search_by_phone(test_client):
    client_data = {
        "name": "Максим",
        "phone": "79991234567"
    }

    response = test_client.post(
        "/clients",
        json=client_data
    )

    assert response.status_code == 201

    created_client = response.json()

    # Поиск существующего клиента
    response = test_client.get(
        "/clients",
        params={"phone": client_data["phone"]}
    )

    assert response.status_code == 200
    assert response.json() == created_client

    # Поиск несуществующего клиента
    response = test_client.get(
        "/clients",
        params={"phone": "79990000000"}
    )

    assert response.status_code == 404