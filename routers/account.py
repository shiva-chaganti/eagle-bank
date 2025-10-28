from decimal import Decimal
from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from database import get_session
from model import (
    Account,
    CreateAccountRequest,
    CreateTransactionRequest,
    Transaction,
    UpdateAccountRequest,
    User,
)
from services.account import (
    add_transaction,
    create_account,
    get_account_by_id,
    get_accounts,
    get_transactions_by_account,
    update_account,
)
from services.auth import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/token")

account_router = APIRouter(prefix="/v1/accounts", tags=["accounts"])


@account_router.post("/", status_code=status.HTTP_201_CREATED)
def create_user_account(
    account_data: CreateAccountRequest,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_session)],
):
    """Create a new account for the authenticated user."""
    payload = decode_token(token)
    authenticated_user_email = payload.get("sub")
    if not authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if the user exists
    user = db.get(User, authenticated_user_email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Create and save the new account
    new_account = create_account(db, authenticated_user_email, account_data.nickname)

    return {
        "account_id": new_account.account_id,
        "user_email": new_account.user_email,
        "nickname": new_account.nickname,
        "balance": f"{new_account.balance.quantize(Decimal('0.01'))}",
    }


@account_router.get("/", status_code=status.HTTP_200_OK)
def get_user_accounts(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_session)],
):
    """Get all accounts associated with the authenticated user."""
    payload = decode_token(token)
    authenticated_user_email = payload.get("sub")
    if not authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    accounts: List[Account] | None = get_accounts(db, authenticated_user_email)
    if accounts is not None:
        return [
            {
                "account_id": account.account_id,
                # "nickname": account.nickname,
                # "balance": f"{account.balance.quantize(Decimal('0.01'))}",
            }
            for account in accounts
        ]
    return []


@account_router.get("/{accountId}", status_code=status.HTTP_200_OK)
def get_account_details(
    accountId: str,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_session)],
):
    """Get details of a specific account linked to the authenticated user."""
    # Decode the token to get the authenticated user's email
    payload = decode_token(token)
    authenticated_user_email = payload.get("sub")
    if not authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch the account from the database
    account = get_account_by_id(db, accountId)
    # account = db.query(Account).filter(Account.account_id == accountId).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    # Check if the account belongs to the authenticated user
    if account.user_email != authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access this account",
        )

    return {
        "account_id": account.account_id,
        "nickname": account.nickname,
        "balance": f"{account.balance.quantize(Decimal('0.01'))}",
    }


@account_router.patch("/{accountId}", status_code=status.HTTP_200_OK)
def update_account_details(
    accountId: str,
    account_data: UpdateAccountRequest,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_session)],
):
    """Update the nickname of an account linked to the authenticated user."""
    # Decode the token to get the authenticated user's email
    payload = decode_token(token)
    authenticated_user_email = payload.get("sub")
    if not authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch the account from the database
    account = get_account_by_id(db, accountId)

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    # Check if the account belongs to the authenticated user
    if account.user_email != authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update this account",
        )

    update_data = account_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(account, key, value)

    updated_account: Account = update_account(db, account)

    return {
        "account_id": updated_account.account_id,
        "nickname": updated_account.nickname,
        "balance": f"{updated_account.balance.quantize(Decimal('0.01'))}",
    }


@account_router.post("/{accountId}/transactions", status_code=status.HTTP_201_CREATED)
def create_transaction(
    accountId: str,
    transaction_data: CreateTransactionRequest,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_session)],
):
    """Create a transaction for the authenticated user's account."""
    # Decode the token to get the authenticated user's email
    payload = decode_token(token)
    authenticated_user_email = payload.get("sub")
    if not authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch the account from the database
    account = get_account_by_id(db, accountId)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    # Check if the account belongs to the authenticated user
    if account.user_email != authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform transactions on this account",
        )

    try:
        transaction: Transaction = add_transaction(
            db,
            account,
            transaction_data.transaction_type,
            transaction_data.amount,
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve),
        )

    return {
        "transaction_id": transaction.transaction_id,
        "timestamp": transaction.timestamp.isoformat(),
        "transaction_type": transaction.transaction_type,
        "account_id": transaction.account_id,
        "amount": f"{transaction.amount.quantize(Decimal('0.01'))}",
        "new_balance": f"{account.balance.quantize(Decimal('0.01'))}",
    }


@account_router.get("/{accountId}/transactions", status_code=status.HTTP_200_OK)
def get_account_transactions(
    accountId: str,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_session)],
):
    """Get all transactions for a specific account linked to the authenticated user."""
    # Decode the token to get the authenticated user's email
    payload = decode_token(token)
    authenticated_user_email = payload.get("sub")
    if not authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch the account from the database
    account = get_account_by_id(db, accountId)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    # Check if the account belongs to the authenticated user
    if account.user_email != authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access transactions for this account",
        )

    # Fetch transactions for the account
    transactions = get_transactions_by_account(db, accountId)
    if transactions is not None:
        return [
            {
                "transaction_id": transaction.transaction_id,
                "timestamp": transaction.timestamp.isoformat(),
                "transaction_type": transaction.transaction_type,
                "amount": f"{transaction.amount.quantize(Decimal('0.01'))}",
            }
            for transaction in transactions
        ]
    return []
