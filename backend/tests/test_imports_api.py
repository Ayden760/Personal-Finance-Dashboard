import io
import unittest

from app.api.endpoints.imports_api import import_trade_republic
from app.core.dtos.transaction_import_response_dto import TransactionImportResponseDto
from fastapi import UploadFile


class StubTransactionImportService:
    def __init__(self, imported_count: int = 3) -> None:
        self.imported_count = imported_count

    def import_trade_republic_csv(self, *_args: object) -> int:
        _ = _args
        return self.imported_count


class TradeRepublicImportApiTests(unittest.TestCase):
    def test_import_returns_transaction_import_response(self) -> None:
        response = import_trade_republic(
            StubTransactionImportService(),
            UploadFile(filename="transactions.csv", file=io.BytesIO(b"csv")),
            "test-token",
        )

        self.assertIsInstance(response, TransactionImportResponseDto)
        self.assertEqual(response.imported_count, 3)
        self.assertEqual(response.message, "Transactions imported successfully.")

    def test_zero_imports_reports_existing_transactions(self) -> None:
        response = import_trade_republic(
            StubTransactionImportService(imported_count=0),
            UploadFile(filename="transactions.csv", file=io.BytesIO(b"csv")),
            "test-token",
        )

        self.assertEqual(response.imported_count, 0)
        self.assertEqual(
            response.message,
            "No transactions were imported because they already exist.",
        )


if __name__ == "__main__":
    unittest.main()
