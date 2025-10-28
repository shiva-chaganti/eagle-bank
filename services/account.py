from typing import List

from sqlmodel import Session, select

from model import Account, Transaction, TransactionType


def get_accounts(db: Session, user_email: str) -> List[Account] | None:
    """Get all accounts associated with the authenticated user."""
    statement = select(Account).where(Account.user_email == user_email)
    accounts = db.exec(statement)
    if accounts:
        return [account for account in accounts]
    return None


def get_account_by_id(db: Session, account_id: str) -> Account | None:
    """Get an account by its ID."""
    account = db.get(Account, account_id)
    return account


def create_account(db: Session, user_email: str, nickname: str) -> Account:
    """Create a new account for the authenticated user."""
    new_account = Account(
        user_email=user_email,
        nickname=nickname,
    )
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


def update_account(db: Session, account: Account) -> Account:
    """Update an existing account in the database."""
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def add_transaction(
    db: Session, account: Account, transaction_type: TransactionType, amount
) -> Transaction:
    """Add a transaction to an account and update the account balance."""

    if transaction_type == TransactionType.DEPOSIT:
        account.balance += amount
    elif transaction_type == TransactionType.WITHDRAWAL:
        if account.balance < amount:
            raise ValueError("Insufficient funds for withdrawal.")
        account.balance -= amount
    else:
        raise ValueError("Invalid transaction type.")

    transaction = Transaction(
        account_id=account.account_id,
        amount=amount,
        transaction_type=transaction_type,
    )

    db.add(transaction)
    db.add(account)
    db.commit()

    db.refresh(transaction)
    db.refresh(account)

    return transaction


def get_transactions_by_account(
    db: Session, account_id: str
) -> List[Transaction] | None:
    """Get all transactions for a specific account."""
    statement = select(Transaction).where(Transaction.account_id == account_id)
    transactions = db.exec(statement)
    if transactions:
        return [transaction for transaction in transactions]
    return None
