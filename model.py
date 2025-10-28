import uuid
from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, EmailStr, field_validator
from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    email: str = Field(primary_key=True)
    full_name: str
    password_hash: str


class Account(SQLModel, table=True):
    account_id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    user_email: EmailStr = Field(foreign_key="user.email")
    nickname: str = Field(default="Checking")
    balance: Decimal = Field(default=0.0)

    @field_validator("balance", mode="before")
    def round_balance(cls, value: Decimal) -> Decimal:
        if isinstance(value, Decimal):
            return value.quantize(Decimal("0.01"))


class TransactionType(str, Enum):
    WITHDRAWAL = "withdrawal"
    DEPOSIT = "deposit"


class Transaction(SQLModel, table=True):
    transaction_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()), primary_key=True
    )
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    transaction_type: TransactionType
    account_id: str = Field(foreign_key="account.account_id")
    amount: Decimal

    @field_validator("amount", mode="before")
    def round_balance(cls, value: Decimal) -> Decimal:
        if isinstance(value, Decimal):
            return value.quantize(Decimal("0.01"))


class UserRequest(BaseModel):
    email: EmailStr
    full_name: str
    password: str

    @field_validator("email")
    def validate_email_domain(cls, value: str) -> str:
        if not value.endswith("@eaglebank.com"):
            raise ValueError("Email must belong to the eaglebank.com domain")
        return value


class UpdateUserRequest(BaseModel):
    full_name: str | None = None
    password: str | None = None


class CreateAccountRequest(BaseModel):
    nickname: str


class UpdateAccountRequest(BaseModel):
    nickname: str


class CreateTransactionRequest(BaseModel):
    transaction_type: TransactionType
    amount: Decimal


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
