from sqlmodel import Session

from model import User


def add_user(db: Session, email: str, full_name: str, password_hash: str) -> User:
    """Create a new user in the database."""
    user = User(
        email=email,
        full_name=full_name,
        password_hash=password_hash,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user: User) -> User:
    """Update an existing user in the database."""
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
