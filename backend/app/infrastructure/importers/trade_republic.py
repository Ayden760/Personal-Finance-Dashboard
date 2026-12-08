import csv
from datetime import datetime
from decimal import Decimal
from typing import TextIO

from app.core.dtos.parsed_investment_transaction import ParsedInvenstmentTransaction
from app.core.dtos.parsed_transaction import ParsedTransaction
from app.core.dtos.parsed_transaction_details import ParsedTransactionDetails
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
        list[ParsedTransactionDetails],
    ]:
        reader = csv.DictReader(file)
        transactions = []
        investment_transactions: list[ParsedInvenstmentTransaction | None] = []
        transactions_details: list[ParsedTransactionDetails | None] = []

        for row in reader:
            transactions.append(self.parse_row(row))

            if row.get("asset_class"):
                investment_transactions.append(self.parse_investment_row(row))
            else:
                investment_transactions.append(None)
            transactions_details.append(self.parse_details_row(row))

        return transactions, investment_transactions, transactions_details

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

    def parse_investment_row(self, row: dict[str, str]) -> ParsedInvenstmentTransaction:
        return ParsedInvenstmentTransaction(
            asset_class=AssetClass(row["asset_class"].strip().lower()),
            shares=parse_optional_decimal(row.get("shares")),
            price=parse_optional_decimal(row.get("price")),
        )

    def parse_details_row(self, row: dict[str, str]) -> ParsedTransactionDetails:
        return ParsedTransactionDetails(
            account_type=row.get("accout_type") or None,
            original_amount=parse_optional_decimal(row.get("original_amount")),
            original_currency=row.get("original_currency") or None,
            fx_rate=parse_optional_decimal(row.get("fx_rate")),
            external_transaction_id=row.get("transaction_id") or None,
            counterparty_name=row.get("counterparty_name") or None,
            counterparty_iban=row.get("counterparty_iban") or None,
            payment_reference=row.get("payment_reference") or None,
            mcc_code=row.get("mcc_code") or None,
        )
