import datetime
import unittest

from app.core.exceptions.user_exceptions import UserAlreadyExistsError
from app.core.models.base import Base

# Imported to register the model with SQLAlchemy metadata.
from app.core.models.investment_transaction import InvestmentTransaction  # noqa: F401
from app.core.models.transaction import Transaction  # noqa: F401
from app.core.models.transaction_details import TransactionDetails  # noqa: F401
from app.core.models.transaction_import import TransactionImport  # noqa: F401
from app.core.models.user import User
from app.infrastructure.repositories.user_repository import UserRepository
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


class UserRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine("sqlite://")
        Base.metadata.create_all(self.engine)
        self.session = Session(self.engine, autoflush=False)
        self.repository = UserRepository(self.session)
        self.addCleanup(self.engine.dispose)
        self.addCleanup(self.session.close)

    @staticmethod
    def create_user(
        username: str = "alice",
        email: str = "alice@example.com",
        token_hash: str | None = "hash-1",
    ) -> User:
        return User(
            username=username,
            email=email,
            hashed_password="hashed-password",
            email_verified=False,
            email_verification_token_hash=token_hash,
            email_verification_expires_at=(
                datetime.datetime.now() + datetime.timedelta(minutes=30)
            ).replace(tzinfo=None),
        )

    def test_create_user_persists_and_refreshes_it(self) -> None:
        user = self.repository.create_user(self.create_user())

        self.assertIsNotNone(user.id)
        self.assertEqual(self.repository.get_by_username("alice"), user)

    def test_duplicate_username_raises_user_already_exists(self) -> None:
        self.repository.create_user(self.create_user())

        duplicate = self.create_user(email="other@example.com")
        with self.assertRaises(UserAlreadyExistsError):
            self.repository.create_user(duplicate)

    def test_duplicate_email_raises_user_already_exists(self) -> None:
        self.repository.create_user(self.create_user())

        duplicate = self.create_user(username="bob", email="alice@example.com")
        with self.assertRaises(UserAlreadyExistsError):
            self.repository.create_user(duplicate)

    def test_verify_email_token_updates_user(self) -> None:
        user = self.repository.create_user(self.create_user(token_hash="hash-1"))

        self.assertTrue(self.repository.verify_email_token("hash-1"))
        self.session.refresh(user)
        self.assertTrue(user.email_verified)
        self.assertIsNone(user.email_verification_token_hash)
        self.assertIsNone(user.email_verification_expires_at)

    def test_verify_email_token_rejects_unknown_hash(self) -> None:
        self.assertFalse(self.repository.verify_email_token("unknown-hash"))

    def test_verify_email_token_cannot_be_reused(self) -> None:
        self.repository.create_user(self.create_user(token_hash="hash-1"))

        self.assertTrue(self.repository.verify_email_token("hash-1"))
        self.assertFalse(self.repository.verify_email_token("hash-1"))


if __name__ == "__main__":
    unittest.main()
