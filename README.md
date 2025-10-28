# Eagle Bank API

## Description
Eagle Bank API is a simple banking API designed to manage user accounts and transactions. It provides endpoints for account creation, fetching account details, updating account information, and handling transactions. The API ensures strict validation, authentication, and authorization to maintain data integrity and security.

## Specifications
- **Authentication**: OAuth2 with Bearer Token.
- **Endpoints**:
  - `GET /v1/users/{userId}`: Fetch details of a specific user.
  - `POST /v1/users/`: Create a new user.
  - `PATCH /v1/users/{userId}`: Update details of a specific user.
  - `POST /v1/accounts/`: Create a new account.
  - `GET /v1/accounts/`: Fetch all accounts for the authenticated user.
  - `GET /v1/accounts/{accountId}`: Fetch details of a specific account.
  - `PATCH /v1/accounts/{accountId}`: Update account details.
  - `POST /v1/accounts/{accountId}/transactions`: Create a transaction for an account.
  - `GET /v1/accounts/{accountId}/transactions`: Fetch all transactions for a specific account.

- **Validation**: Ensures proper transaction amounts and account ownership.
- **Error Handling**: Provides structured error responses for invalid requests.

## Tech Stack
- **API Framework**: FastAPI https://fastapi.tiangolo.com/
- **Testing Framework**: pytest https://docs.pytest.org/en/stable/
- **Database**: sqlite https://sqlite.org/
- **ORM**: SQLModel (built on SQLAlchemy) https://sqlmodel.tiangolo.com/
- **Authentication**: OAuth2 with Bearer Token https://oauth.net/2/
- **Data Validation**: Pydantic https://docs.pydantic.dev/latest/
- **Package manager**: uv https://docs.astral.sh/uv/

## Instructions to Run

### Prerequisites
- Python 3.12+
- `uv` package manager

### Setup
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd eagle-bank-api
   ```

2. Install dependencies:
   ```bash
   uv install
   ```

4. Run the application:
   ```bash
   uv run main.py
   ```

5. Access the API documentation:
   - Open your browser and navigate to `http://127.0.0.1:8000/docs` for the Swagger UI.

### Testing
- Run unit tests:
  ```bash
  pytest
  ```
