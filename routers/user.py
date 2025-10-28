from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from database import get_session
from model import UpdateUserRequest, User, UserRequest
from services.auth import decode_token, get_password_hash
from services.user import add_user, update_user

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/token")

user_router = APIRouter(prefix="/v1/users", tags=["users"])


@user_router.get("/{userId}", response_model=User)
def read_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    userId: str,
    db: Annotated[Session, Depends(get_session)],
) -> User:
    payload = decode_token(token)
    sub = payload.get("sub")
    requested_user = db.get(User, userId)
    if not requested_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    if sub is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    current_user: User | None = db.get(User, sub)
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if current_user.email != userId:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user",
        )
    return current_user


@user_router.post("/", status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserRequest,
    db: Session = Depends(get_session),
):
    """Create a new user."""
    # Check if the user already exists
    existing_user = db.get(User, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists",
        )

    hashed_password = get_password_hash(user_data.password)
    add_user(db, user_data.email, user_data.full_name, hashed_password)

    return {"message": "User created successfully"}


@user_router.patch("/{userId}", response_model=User)
def update_user_details(
    userId: str,
    user_data: UpdateUserRequest,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_session)],
):
    """Update details of the currently authenticated user."""
    # Decode the token to get the authenticated user's email
    payload = decode_token(token)
    authenticated_user_email = payload.get("sub")
    if not authenticated_user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch the user from the database
    user = db.get(User, userId)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Check if the authenticated user is trying to update their own details
    if authenticated_user_email != userId:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to update this user's details",
        )

    # Update the user's details
    if user_data.full_name:
        user.full_name = user_data.full_name
    if user_data.password:
        user.password_hash = get_password_hash(user_data.password)

    user = update_user(db, user)

    return user
