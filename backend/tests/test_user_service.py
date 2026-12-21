import unittest
from unittest.mock import patch

from app.core.dtos.user_registration_dto import UserRegistrationDto
from app.core.exceptions.user_exceptions import (
    EmailNotVerifiedError,
    InvalidCredentialsError,
    InvalidVerificationTokenError,
)
from app.core.models.user import User
from app.implementation.services.user_service import UserService


class StubUserRepository:
    def __init__(self) -> None:
        self.created_user: User | None = None
        self.user: User | None = None
        self.verification_valid = True

    def create_user(self, user: User) -> User:
        user.id = 7
        self.created_user = user
        return user

    def verify_email_token(self, _token_hash: str) -> bool:
        return self.verification_valid

    def get_by_username(self, _username: str) -> User | None:
        return self.user


class StubEmailSender:
    def __init__(self) -> None:
        self.recipient: str | None = None
        self.verification_link: str | None = None

    def send_verification_email(self, recipient: str, verification_link: str) -> None:
        self.recipient = recipient
        self.verification_link = verification_link


class UserServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = StubUserRepository()
        self.email_sender = StubEmailSender()
        self.service = UserService(
            self.repository,
            self.email_sender,
            "https://example.com/",
        )

    def test_register_creates_user_and_sends_verification_link(self) -> None:
        data = UserRegistrationDto(
            username="alice",
            email="alice@example.com",
            password="secret123",
        )

        with patch(
            "app.implementation.services.user_service.create_verification_token",
            return_value=("raw-token", "hashed-token"),
        ):
            user = self.service.register(data)

        self.assertEqual(user.id, 7)
        self.assertEqual(user.username, "alice")
        self.assertEqual(user.email, "alice@example.com")
        self.assertFalse(user.email_verified)
        self.assertEqual(user.email_verification_token_hash, "hashed-token")
        self.assertEqual(self.email_sender.recipient, "alice@example.com")
        self.assertIn(
            "/verify-email?token=raw-token", self.email_sender.verification_link
        )

    def test_verify_accepts_valid_token(self) -> None:
        with patch(
            "app.implementation.services.user_service.hash_verification_token",
            return_value="hashed-token",
        ):
            self.service.verify("raw-token")

    def test_verify_rejects_invalid_token(self) -> None:
        self.repository.verification_valid = False

        with self.assertRaises(InvalidVerificationTokenError):
            self.service.verify("invalid-token")

    def test_sign_in_rejects_unknown_user(self) -> None:
        with self.assertRaises(InvalidCredentialsError):
            self.service.sign_in("missing", "password")

    def test_sign_in_rejects_wrong_password(self) -> None:
        self.repository.user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            hashed_password="wrong-hash",
            email_verified=True,
        )

        with (
            patch(
                "app.implementation.services.user_service.verify_password",
                return_value=False,
            ),
            self.assertRaises(InvalidCredentialsError),
        ):
            self.service.sign_in("alice", "wrong")

    def test_sign_in_rejects_unverified_user(self) -> None:
        self.repository.user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            hashed_password="valid-hash",
            email_verified=False,
        )

        with (
            patch(
                "app.implementation.services.user_service.verify_password",
                return_value=True,
            ),
            self.assertRaises(EmailNotVerifiedError),
        ):
            self.service.sign_in("alice", "password")

    def test_sign_in_returns_access_token(self) -> None:
        self.repository.user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            hashed_password="valid-hash",
            email_verified=True,
        )

        with (
            patch(
                "app.implementation.services.user_service.verify_password",
                return_value=True,
            ),
            patch(
                "app.implementation.services.user_service.create_access_token",
                return_value="signed-token",
            ),
        ):
            token = self.service.sign_in("alice", "password")

        self.assertEqual(token, "signed-token")


if __name__ == "__main__":
    unittest.main()
