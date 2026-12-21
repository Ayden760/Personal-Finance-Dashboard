import csv
from datetime import datetime
from decimal import Decimal
from typing import TextIO

from app.core.dtos.parsed_transaction_dto import ParsedTransactionDto
from app.core.enums.asset_class import AssetClass
from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType
from app.core.exceptions.import_exceptions import ImportValidationError
from app.infrastructure.importers.base import BaseImporter
from app.utils.csv_utils import parse_optional_decimal


class TradeRepublicImporter(BaseImporter):
    @staticmethod
    def required_value(row: dict[str, str], field: str) -> str:
        value = (row.get(field) or "").strip()
        if not value:
            raise ImportValidationError(
                field=field,
                message=f"Required CSV field '{field}' is missing or empty.",
            )
        return value

    def parse(self, file: TextIO) -> list[ParsedTransactionDto]:
        reader = csv.DictReader(file)
        transactions = []
        for row in reader:
            transactions.append(self.parse_row(row))

        return transactions

    def parse_row(self, row: dict[str, str]) -> ParsedTransactionDto:
        raw_asset_class = row.get("asset_class")

        datetime_value = self.required_value(row, "datetime")
        category_value = self.required_value(row, "category")
        type_value = self.required_value(row, "type")
        amount_value = self.required_value(row, "amount")
        currency_value = self.required_value(row, "currency")

        try:
            transaction_datetime = datetime.fromisoformat(datetime_value)
        except ValueError as exc:
            raise ValueError(
                f"Required CSV field 'datetime' has an invalid value: {datetime_value!r}"
            ) from exc

        try:
            category = TransactionCategory(category_value.lower())
        except ValueError as exc:
            raise ValueError(
                f"Required CSV field 'category' has an unsupported value: {category_value!r}"
            ) from exc

        try:
            transaction_type = TransactionType(type_value.upper())
        except ValueError as exc:
            raise ValueError(
                f"Required CSV field 'type' has an unsupported value: {type_value!r}"
            ) from exc

        try:
            amount = Decimal(amount_value.replace(".", "").replace(",", "."))
        except Exception as exc:
            raise ValueError(
                f"Required CSV field 'amount' has an invalid value: {amount_value!r}"
            ) from exc

        try:
            asset_class = (
                AssetClass(raw_asset_class.strip().lower())
                if raw_asset_class and raw_asset_class.strip()
                else None
            )
        except ValueError as exc:
            raise ValueError(
                f"CSV field 'asset_class' has an unsupported value: {raw_asset_class!r}"
            ) from exc

        return ParsedTransactionDto(
            datetime=transaction_datetime,
            category=category,
            type=transaction_type,
            name=row.get("name") or None,
            symbol=row.get("symbol") or None,
            amount=amount,
            fee=parse_optional_decimal(row.get("fee")),
            tax=parse_optional_decimal(row.get("tax")),
            currency=currency_value,
            description=row.get("description") or None,
            # investment
            asset_class=asset_class,
            shares=parse_optional_decimal(row.get("shares")),
            price=parse_optional_decimal(row.get("price")),
            # details
            account_type=row.get("account_type") or None,
            original_amount=parse_optional_decimal(row.get("original_amount")),
            original_currency=row.get("original_currency") or None,
            fx_rate=parse_optional_decimal(row.get("fx_rate")),
            external_transaction_id=row.get("transaction_id") or None,
            counterparty_name=row.get("counterparty_name") or None,
            counterparty_iban=row.get("counterparty_iban") or None,
            payment_reference=row.get("payment_reference") or None,
            mcc_code=row.get("mcc_code") or None,
        )
