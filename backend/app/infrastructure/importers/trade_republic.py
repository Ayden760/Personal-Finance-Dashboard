import csv
from datetime import datetime
from decimal import Decimal
from typing import TextIO

from app.core.dtos.parsed_investment_transaction import ParsedInvenstmentTransaction
from app.core.dtos.parsed_transaction import ParsedTransaction
from app.core.enums.asset_class import AssetClass
from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType
from app.infrastructure.importers.base import BaseImporter
from app.utils.csv_utils import parse_optional_decimal


class TradeRepublicImporter(BaseImporter):
    def parse(
        self, file: TextIO
    ) -> tuple[
        list[ParsedTransaction],
        list[ParsedInvenstmentTransaction | None],
    ]:
        reader = csv.DictReader(file)
        transactions = []
        investment_transactions: list[ParsedInvenstmentTransaction | None] = []

        for row in reader:
            transactions.append(self.parse_row(row))

            if row.get("asset_class"):
                investment_transactions.append(self.parseInvestment_row(row))
            else:
                investment_transactions.append(None)

        return transactions, investment_transactions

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

    def parseInvestment_row(self, row: dict[str, str]) -> ParsedInvenstmentTransaction:
        return ParsedInvenstmentTransaction(
            asset_class=AssetClass(row["asset_class"].strip().lower()),
            shares=parse_optional_decimal(row.get("shares")),
            price=parse_optional_decimal(row.get("price")),
        )
