import io
import unittest
from decimal import Decimal

from app.core.enums.asset_class import AssetClass
from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType
from app.core.exceptions.import_exceptions import ImportValidationError
from app.infrastructure.importers.trade_republic import TradeRepublicImporter
from app.utils.csv_utils import parse_optional_decimal


class TradeRepublicImporterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.importer = TradeRepublicImporter()

    def test_parse_returns_complete_transaction(self) -> None:
        csv_text = (
            "datetime,category,type,amount,currency,transaction_id,name,symbol,fee,tax,"
            "description,asset_class,shares,price,account_type,original_amount,"
            "original_currency,fx_rate,counterparty_name,counterparty_iban,payment_reference,mcc_code\n"
            '2026-01-15T10:30:00,cash,BUY,"1234,56",EUR,trade-1,Test Stock,ABC,1.23,0.50,'
            "Stock purchase,stock,2,5,EUR,100,EUR,1,Example Bank,DE123,payment,1234\n"
        )

        parsed = self.importer.parse(io.StringIO(csv_text))

        self.assertEqual(len(parsed), 1)
        transaction = parsed[0]
        self.assertEqual(transaction.amount, Decimal("1234.56"))
        self.assertEqual(transaction.category, TransactionCategory.CASH)
        self.assertEqual(transaction.type, TransactionType.BUY)
        self.assertEqual(transaction.asset_class, AssetClass.STOCK)
        self.assertEqual(transaction.fee, Decimal("1.23"))
        self.assertEqual(transaction.tax, Decimal("0.50"))
        self.assertEqual(transaction.shares, Decimal(2))
        self.assertEqual(transaction.price, Decimal(5))

    def test_parse_optional_fields_remain_none(self) -> None:
        csv_text = (
            "datetime,category,type,amount,currency,transaction_id\n"
            "2026-01-15T10:30:00,cash,TRANSFER_INBOUND,10.00,EUR,trade-2\n"
        )

        transaction = self.importer.parse(io.StringIO(csv_text))[0]

        self.assertIsNone(transaction.name)
        self.assertIsNone(transaction.asset_class)
        self.assertIsNone(transaction.fee)
        self.assertEqual(transaction.external_transaction_id, "trade-2")

    def test_missing_required_field_raises_validation_error(self) -> None:
        row = {
            "datetime": "",
            "category": "cash",
            "type": "BUY",
            "amount": "10",
            "currency": "EUR",
        }

        with self.assertRaises(ImportValidationError) as context:
            self.importer.parse_row(row)

        self.assertEqual(context.exception.field, "datetime")

    def test_unsupported_category_raises_value_error(self) -> None:
        row = {
            "datetime": "2026-01-15T10:30:00",
            "category": "unknown",
            "type": "BUY",
            "amount": "10",
            "currency": "EUR",
        }

        with self.assertRaisesRegex(ValueError, "unsupported value"):
            self.importer.parse_row(row)

    def test_unsupported_asset_class_raises_value_error(self) -> None:
        row = {
            "datetime": "2026-01-15T10:30:00",
            "category": "cash",
            "type": "BUY",
            "amount": "10",
            "currency": "EUR",
            "asset_class": "crypto",
        }

        with self.assertRaisesRegex(ValueError, "unsupported value"):
            self.importer.parse_row(row)


class CsvUtilsTests(unittest.TestCase):
    def test_parse_optional_decimal_handles_german_format(self) -> None:
        self.assertEqual(parse_optional_decimal("1.234,56"), Decimal("1234.56"))

    def test_parse_optional_decimal_handles_empty_values(self) -> None:
        for value in (None, "", "  ", "-", "—"):
            with self.subTest(value=value):
                self.assertIsNone(parse_optional_decimal(value))

    def test_parse_optional_decimal_handles_currency_and_whitespace(self) -> None:
        self.assertEqual(parse_optional_decimal("  12,50 EUR  "), Decimal("12.50"))

    def test_parse_optional_decimal_rejects_invalid_value(self) -> None:
        with self.assertRaisesRegex(ValueError, "Invalid fee value"):
            parse_optional_decimal("not-a-number")


if __name__ == "__main__":
    unittest.main()
