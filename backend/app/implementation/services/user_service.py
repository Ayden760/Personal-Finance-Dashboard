from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from urllib.parse import urlencode

from app.core.dtos.user_registration import UserRegistration
from app.core.exceptions.user_exceptions import (
    EmailNotVerifiedError,
    InvalidCredentialsError,
)
from app.core.models.user import User
from app.core.security import create_access_token
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

token = token_urlsafe(32)
token_hash = sha256(token.encode()).hexdigest()


class UserService:
    def __init__(self, repository, email_sender, frontend_base_url):
        self.repository = repository
        self.email_sender = email_sender
        self.frontend_base_url = frontend_base_url

    def register(self, data: UserRegistration) -> User:
        raw_token = token_urlsafe(32)
        token_hash = sha256(raw_token.encode()).hexdigest()

        user = User(
            username=data.username,
            email=str(data.email),
            hashed_password=password_hash.hash(data.password.get_secret_value()),
            email_verified=False,
            email_verification_token_hash=token_hash,
            email_verification_expires_at=(
                datetime.now(UTC) + timedelta(minutes=30)
            ).replace(tzinfo=None),
        )
        created_user = self.repository.create_user(user)
        query = urlencode({"token": raw_token})
        verification_link = f"{self.frontend_base_url.rstrip('/')}/verify-email?{query}"

        self.email_sender.send_verification_email(
            recipient=created_user.email,
            verification_link=verification_link,
        )
        return created_user

    def verify(self, confirmation_token: str) -> User:
        token_hash = sha256(confirmation_token.encode()).hexdigest()
        return self.repository.verify_user(token_hash)

    def sign_in(self, username, password) -> str:
        user = self.repository.get_by_username(username)

        if user is None or not password_hash.verify(password, user.hashed_password):
            raise InvalidCredentialsError()

        if not user.email_verified:
            raise EmailNotVerifiedError()

        return create_access_token({"sub": str(user.id)})
