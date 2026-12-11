def test_visit_limit(test_client):
    # Регистрация клиента
    response = test_client.post(
        "/clients",
        json={
            "name": "Максим",
            "phone": "79991234567"
        }
    )

    assert response.status_code == 201
    client_id = response.json()["id"]

    # Покупка разового абонемента
    response = test_client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 1}
    )

    assert response.status_code == 201

    membership = response.json()
    membership_id = membership["id"]

    assert membership["remaining_visits"] == 1

    # Первое посещение
    response = test_client.post(
        f"/clients/{client_id}/visits"
    )

    assert response.status_code == 201

    visit = response.json()

    assert visit["id"] > 0
    assert visit["membership_id"] == membership_id
    assert visit["remaining_visits"] == 0

    # Повторное посещение
    response = test_client.post(
        f"/clients/{client_id}/visits"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Нет активного абонемента"
    )

    # Проверка истории посещений
    response = test_client.get(
        f"/clients/{client_id}/visits"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_unlimited_membership(test_client):
    # Регистрация клиента
    response = test_client.post(
        "/clients",
        json={
            "name": "Максим",
            "phone": "79991234567"
        }
    )

    assert response.status_code == 201
    client_id = response.json()["id"]

    # Покупка безлимитного абонемента
    response = test_client.post(
        f"/clients/{client_id}/memberships",
        json={"plan_id": 3}
    )

    assert response.status_code == 201

    membership = response.json()
    membership_id = membership["id"]

    assert membership["remaining_visits"] is None

    # Десять последовательных посещений
    for _ in range(10):
        response = test_client.post(
            f"/clients/{client_id}/visits"
        )

        assert response.status_code == 201

        visit = response.json()

        assert visit["membership_id"] == membership_id
        assert visit["remaining_visits"] is None

    # Проверка состояния абонемента
    response = test_client.get(
        f"/clients/{client_id}"
    )

    assert response.status_code == 200

    membership = response.json()["active_membership"]

    assert membership is not None
    assert membership["id"] == membership_id
    assert membership["remaining_visits"] is None

    # Проверка истории посещений
    response = test_client.get(
        f"/clients/{client_id}/visits"
    )

    assert response.status_code == 200
    assert len(response.json()) == 10