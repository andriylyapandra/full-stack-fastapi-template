from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import select

from app.api.deps import SessionDep, get_current_admin
from app.core.security import get_password_hash
from app.models import (
    User,
    UserPublic,
)

router = APIRouter(
    tags=["private"], prefix="/private", dependencies=[Depends(get_current_admin)]
)


class PrivateUserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    is_verified: bool = False


@router.post(
    "/users/", response_model=UserPublic, dependencies=[Depends(get_current_admin)]
)
def create_user(user_in: PrivateUserCreate, session: SessionDep) -> Any:
    """
    Create a new user.
    """

    if session.exec(select(User).where(User.email == user_in.email)).first():
        raise HTTPException(
            status_code=409, detail="User with this email already exists"
        )

    user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
    )

    session.add(user)
    session.commit()

    return user
