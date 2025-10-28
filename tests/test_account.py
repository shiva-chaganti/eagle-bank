def test_create_account_success(test_db, api_client):
    """Test successfully creating an account for the authenticated user."""
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = api_client.post(
        "/v1/accounts",
        headers={"Authorization": f"Bearer {token}"},
        json={"nickname": "testaccount"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "account_id" in data
    assert data["user_email"] == "testuser@example.com"
    assert data["nickname"] == "testaccount"


def test_create_account_unauthorized(api_client):
    """Test creating an account without authentication."""
    response = api_client.post(
        "/v1/accounts",
        json={"nickname": "testaccount"},
    )
    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Not authenticated"


def test_get_user_accounts_no_accounts_success(test_db, api_client):
    """Test fetching accounts for the authenticated user."""
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "otheruser@example.com", "password": "otherpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = api_client.get(
        "/v1/accounts",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0


def test_get_user_accounts_multiple_accounts_success(test_db, api_client):
    """Test fetching accounts for the authenticated user."""
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = api_client.get(
        "/v1/accounts",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
