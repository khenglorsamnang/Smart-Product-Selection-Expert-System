from app import create_app


def test_home_page():
    app = create_app()
    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"Smart Product Selection" in response.data


def test_programming_recommendation():
    app = create_app()
    client = app.test_client()
    response = client.post("/recommend", data={
        "category": "laptop",
        "budget": "500",
        "purpose": "programming",
        "minimum_ram": "16",
        "minimum_storage": "512",
    })

    assert response.status_code == 200
    assert b"Laptop Programming Pro" in response.data
