from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.connexion import get_db
from app.schemas.user import UserRegister, UserResponse
from app.schemas.user import TokenResponse
from app.services import auth_service
from app.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", response_model=UserResponse)
def register(
    data: UserRegister,
    db: Session = Depends(get_db)
):

    try:
        return auth_service.register(
            db,
            data.email,
            data.password
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    token = auth_service.login(
        db,
        form.username,
        form.password
    )

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserResponse)
def me(
    current_user=Depends(get_current_user)
):

    return current_user