def test_duplicate_membership(test_client):
    client_data = {
        "name": "Максим",
        "phone": "79991234567"
    }

    response = test_client.post(
        "/clients",
        json=client_data
    )

    assert response.status_code == 201

    client_id = response.json()["id"]

    # Покупка первого абонемента
    response = test_client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 2}
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["client_id"] == client_id
    assert data["plan_id"] == 2
    assert data["remaining_visits"] == 8

    response = test_client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 3}
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "У клиента уже есть активный абонемент"
    )