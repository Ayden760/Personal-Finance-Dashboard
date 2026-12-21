from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from app.core.dtos.user_registration_dto import UserRegistrationDto
from app.core.exceptions.user_exceptions import (
    EmailNotVerifiedError,
    InvalidCredentialsError,
    InvalidVerificationTokenError,
)
from app.core.models.user import User
from app.core.security.access_token import create_access_token
from app.core.security.email_verification import (
    create_verification_token,
    hash_verification_token,
)
from app.utils.password import hash_password, verify_password


class UserService:
    def __init__(self, repository, email_sender, frontend_base_url):
        self.repository = repository
        self.email_sender = email_sender  # only used by register
        self.frontend_base_url = (
            frontend_base_url  # this to if service gets bigger make userregisterservice
        )

    def register(self, data: UserRegistrationDto) -> User:
        raw_token, token_hash = create_verification_token()

        user = User(
            username=data.username,
            email=str(data.email),
            hashed_password=hash_password(data.password.get_secret_value()),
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

    def verify(self, verification_token: str) -> None:
        token_hash = hash_verification_token(verification_token)

        verified = self.repository.verify_email_token(token_hash)
        if not verified:
            raise InvalidVerificationTokenError

    def sign_in(self, username, password) -> str:
        user = self.repository.get_by_username(username)

        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()

        if not user.email_verified:
            raise EmailNotVerifiedError()

        return create_access_token(str(user.id))
