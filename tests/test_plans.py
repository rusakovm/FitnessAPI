def test_get_plans(test_client):
    response = test_client.get("/plans")

    assert response.status_code == 200

    plans = response.json()

    assert len(plans) == 3