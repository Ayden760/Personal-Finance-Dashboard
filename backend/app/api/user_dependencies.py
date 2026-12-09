from typing import Annotated

from app.implementation.services.user_service import (
    UserService,
)
from app.infrastructure.database import get_db
from app.infrastructure.repositories.user_repository import (
    UserRepository,
)
from fastapi import Depends
from sqlalchemy.orm import Session


def get_user_service(
    db: Annotated[Session, Depends(get_db)],
) -> UserService:
    return UserService(
        repository=UserRepository(db),
    )


UserServiceDependency = Annotated[
    UserService,
    Depends(get_user_service),
]
