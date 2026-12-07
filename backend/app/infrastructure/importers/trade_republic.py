import csv
from datetime import datetime
from decimal import Decimal
from typing import TextIO

from app.core.dtos.parsed_transaction import ParsedTransaction
from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType
from app.infrastructure.importers.base import BaseImporter
from app.utils.csv_utils import parse_optional_decimal


class TradeRepublicImporter(BaseImporter):
    def parse(self, file: TextIO) -> list[ParsedTransaction]:
        reader = csv.DictReader(file)
        transactions = []

        for row in reader:
            transaction = self.parse_row(row)
            transactions.append(transaction)

        return transactions

    def parse_row(self, row: dict[str, str]) -> ParsedTransaction:

        return ParsedTransaction(
            datetime=datetime.fromisoformat(row["datetime"]),
            category=TransactionCategory(row["category"].strip().lower()),
            type=TransactionType(row["type"].strip().upper()),
            name=row.get("name") or None,
            symbol=row.get("symbol") or None,
            amount=Decimal(row["amount"].replace(".", "").replace(",", ".")),
            fee=parse_optional_decimal(row.get("fee")),
            tax=parse_optional_decimal(row.get("tax")),
            currency=row["currency"].strip(),
            description=row.get("description") or None,
        )
