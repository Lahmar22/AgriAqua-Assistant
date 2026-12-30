from sqlalchemy.orm import Session

from app.repositories import user_repository
from app.security.jwt import (
    hash_password,
    verify_password,
    create_access_token
)


def register(db: Session, email: str, password: str):

    existing_user = user_repository.get_by_email(
        db, email
    )

    if existing_user:
        raise ValueError("Email already registered")

    user = user_repository.create(
        db,
        {
            "email": email,
            "hashed_password": hash_password(password)
        }
    )

    return user


def login(db: Session, email: str, password: str):

    user = user_repository.get_by_email(db, email)

    if not user or not verify_password(
        password,
        user.hashed_password
    ):
        return None

    if not user.is_active:
        return None

    token = create_access_token({
        "sub": str(user.id)
    })

    return token