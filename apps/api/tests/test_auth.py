def test_register_sets_cookie_and_returns_session(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Lucia Perez",
            "email": "lucia@example.com",
            "dni": "30111222",
            "password": "password123",
        },
    )

    assert response.status_code == 201
    assert response.json()["user"]["email"] == "lucia@example.com"
    assert "certdom_session" in response.cookies

    me = client.get("/auth/me")
    assert me.status_code == 200
    assert me.json()["user"]["full_name"] == "Lucia Perez"
