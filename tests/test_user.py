def test_get_user_details_success(test_db, api_client):
    """Test fetching details of the currently authenticated user."""
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = api_client.get(
        "/v1/users/testuser@example.com",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert data["full_name"] == "Test User"


def test_get_user_details_forbidden(test_db, api_client):
    """Test fetching details of another user is forbidden."""
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = api_client.get(
        "/v1/users/otheruser@example.com",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403
    data = response.json()
    assert data["detail"] == "Not authorized to access this user"


def test_get_non_existent_user_not_found(test_db, api_client):
    """Test fetching details of a nonexistent user."""
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = api_client.get(
        "/v1/users/harry@example.com",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "User not found"


def test_create_user_success(test_db, api_client):
    """Test creating a new user successfully."""
    response = api_client.post(
        "/v1/users",
        json={
            "email": "newuser@eaglebank.com",
            "full_name": "New User",
            "password": "securepassword",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "User created successfully"


def test_create_user_duplicate_email(test_db, api_client):
    """Test creating a user with an existing email."""
    response = api_client.post(
        "/v1/users",
        json={
            "email": "testuser@eaglebank.com",
            "full_name": "Test User",
            "password": "testpassword",
        },
    )
    assert response.status_code == 201

    response = api_client.post(
        "/v1/users",
        json={
            "email": "testuser@eaglebank.com",
            "full_name": "Test User Duplicate",
            "password": "testpassword",
        },
    )
    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "A user with this email already exists"


def test_create_user_invalid_email_domain(test_db, api_client):
    """Test creating a user with an invalid email domain."""
    response = api_client.post(
        "/v1/users",
        json={
            "email": "newuser@gmail.com",
            "full_name": "Invalid Domain User",
            "password": "securepassword",
        },
    )
    assert response.status_code == 422
    data = response.json()
    assert (
        data["detail"][0]["msg"]
        == "Value error, Email must belong to the eaglebank.com domain"
    )


def test_update_user_details_success(test_db, api_client):
    """Test successfully updating the authenticated user's details."""
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Update user details
    response = api_client.patch(
        "/v1/users/testuser@example.com",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Updated Test User",
            "password": "testpassword",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert data["full_name"] == "Updated Test User"


def test_update_user_details_forbidden(test_db, api_client):
    """Test forbidden access when trying to update another user's details."""
    # Log in to get the access token
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Attempt to update another user's details
    response = api_client.patch(
        "/v1/users/otheruser@example.com",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Updated User",
            "password": "testpassword",
        },
    )
    assert response.status_code == 403
    data = response.json()
    assert data["detail"] == "You are not allowed to update this user's details"


def test_update_user_details_not_found(test_db, api_client):
    """Test updating a user that does not exist."""
    # Log in to get the access token
    login_response = api_client.post(
        "/v1/auth/token",
        data={"username": "testuser@example.com", "password": "testpassword"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Attempt to update a non-existent user
    response = api_client.patch(
        "/v1/users/nonexistentuser@example.com",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Nonexistent User",
            "password": "doesnotexistpassword",
        },
    )
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "User not found"
