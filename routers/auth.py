from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from database import get_session
from model import TokenResponse, User
from services.auth import authenticate_user, create_access_token
from settings import settings

auth_router = APIRouter(prefix="/v1/auth", tags=["auth"])


@auth_router.post("/token", response_model=TokenResponse)
def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_session)],
):
    user: User | None = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(
        {"sub": str(user.email)}, expires_minutes=settings.jwt_expire_minutes
    )
    return TokenResponse(access_token=token, token_type="bearer")
