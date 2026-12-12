from datetime import UTC, datetime
from sqlite3 import IntegrityError

from app.core.exceptions.user_exceptions import (
    InvalidVerificationTokenError,
)
from app.core.models.user import User
from pwdlib import PasswordHash
from sqlalchemy import select, update
from sqlalchemy.orm import Session

password_hash = PasswordHash.recommended()


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_user(self, user: User) -> User:

        self.db.add(user)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise

        self.db.refresh(user)
        return user

    def verify_user(self, token_hash: str):
        user = self.db.scalar(
            select(User).where(User.email_verification_token_hash == token_hash)
        )

        if user is None:
            raise InvalidVerificationTokenError

        now = datetime.now(UTC).replace(tzinfo=None)

        # with this code token cannot be used succesful more than once
        result = self.db.execute(
            update(User)
            .where(
                User.id == user.id,
                User.email_verified.is_(False),
                User.email_verification_token_hash == token_hash,
                User.email_verification_expires_at > now,
            )
            .values(
                email_verified=True,
                email_verification_token_hash=None,
                email_verification_expires_at=None,
            )
        )

        if result.rowcount != 1:
            self.db.rollback()
            raise InvalidVerificationTokenError

        self.db.commit()
        self.db.refresh(user)
        return user

    def get_by_username(self, username: str) -> User | None:
        return self.db.scalar(select(User).where(User.username == username))
