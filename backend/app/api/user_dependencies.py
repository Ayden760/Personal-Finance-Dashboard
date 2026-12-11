from typing import Annotated

from app.core.config import settings
from app.implementation.services.user_service import (
    UserService,
)
from app.infrastructure.database import get_db
from app.infrastructure.email.email_sender import EmailSender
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
        email_sender=EmailSender(),
        frontend_base_url=settings.frontend_base_url,
    )


UserServiceDependency = Annotated[
    UserService,
    Depends(get_user_service),
]
