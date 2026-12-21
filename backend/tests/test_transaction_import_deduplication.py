import datetime
import decimal
import unittest
from unittest.mock import patch

from app.core.dtos.parsed_transaction_dto import ParsedTransactionDto
from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType
from app.core.models.base import Base
from app.core.models.transaction import Transaction
from app.core.models.user import User
from app.implementation.services.transaction_import_service import (
    TransactionImportService,
)
from app.infrastructure.repositories.transaction_import_repository import (
    TransactionImportRepository,
)
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session


class StaticImporter:
    def __init__(self, parsed_transactions: list[ParsedTransactionDto]) -> None:
        self.parsed_transactions = parsed_transactions

    def parse(self, _file: object) -> list[ParsedTransactionDto]:
        return self.parsed_transactions


class TransactionImportDeduplicationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine("sqlite://")
        Base.metadata.create_all(self.engine)
        self.session = Session(self.engine, autoflush=False)
        self.session.add(
            User(
                id=1,
                username="test-user",
                email="test@example.com",
                hashed_password="test-hash",
            )
        )
        self.session.commit()
        self.addCleanup(self.engine.dispose)
        self.addCleanup(self.session.close)

    @staticmethod
    def parsed_transaction(external_id: str) -> ParsedTransactionDto:
        return ParsedTransactionDto(
            datetime=datetime.datetime(2026, 1, 1),
            category=TransactionCategory.CASH,
            type=TransactionType.TRANSFER_INBOUND,
            amount=decimal.Decimal("10.00"),
            currency="EUR",
            external_transaction_id=external_id,
        )

    def import_transactions(
        self, parsed_transactions: list[ParsedTransactionDto]
    ) -> int:
        service = TransactionImportService(
            StaticImporter(parsed_transactions),
            TransactionImportRepository(self.session),
        )
        with patch(
            "app.implementation.services.transaction_import_service.decode_access_token",
            return_value=1,
        ):
            return service.import_trade_republic_csv(
                None,
                "test.csv",
                "test-token",
            )

    def transaction_count(self) -> int:
        return self.session.scalar(select(func.count()).select_from(Transaction)) or 0

    def test_reimport_skips_existing_transactions(self) -> None:
        parsed = [self.parsed_transaction("trade-1")]

        self.assertEqual(self.import_transactions(parsed), 1)
        stored = self.session.scalar(select(Transaction))
        self.assertIsNotNone(stored)
        assert stored is not None
        self.assertIsNotNone(stored.import_id)

        self.assertEqual(self.import_transactions(parsed), 0)
        self.assertEqual(self.transaction_count(), 1)

    def test_duplicate_ids_in_same_import_are_saved_once(self) -> None:
        parsed = [
            self.parsed_transaction("trade-1"),
            self.parsed_transaction("trade-1"),
        ]

        self.assertEqual(self.import_transactions(parsed), 1)
        self.assertEqual(self.transaction_count(), 1)

    def test_reimport_skips_legacy_rows_without_import_link(self) -> None:
        legacy_transaction = Transaction(
            user_id=1,
            datetime=datetime.datetime(2026, 1, 1),
            category=TransactionCategory.CASH,
            type=TransactionType.TRANSFER_INBOUND,
            amount=decimal.Decimal("10.00"),
            currency="EUR",
            external_transaction_id="legacy-1",
        )
        self.session.add(legacy_transaction)
        self.session.commit()

        self.assertEqual(
            self.import_transactions([self.parsed_transaction("legacy-1")]),
            0,
        )
        self.assertEqual(self.transaction_count(), 1)


if __name__ == "__main__":
    unittest.main()
