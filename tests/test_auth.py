def test_login_success(test_db, api_client):
    """Test successful login with valid credentials."""
    response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(test_db, api_client):
    """Test login failure with an invalid password."""
    response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Incorrect email or password"


def test_login_nonexistent_user(test_db, api_client):
    """Test login failure with a nonexistent user."""
    response = api_client.post(
        "/v1/auth/token",
        data={"username": "nonexistent@example.com", "password": "testpassword"},
    )
    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Incorrect email or password"
