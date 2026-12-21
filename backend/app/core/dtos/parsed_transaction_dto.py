from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.core.enums.asset_class import AssetClass
from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType


@dataclass
class ParsedTransactionDto:
    datetime: datetime
    category: TransactionCategory
    type: TransactionType
    amount: Decimal
    currency: str
    external_transaction_id: str

    name: str | None = None
    symbol: str | None = None

    fee: Decimal | None = None
    tax: Decimal | None = None

    description: str | None = None

    # investment
    asset_class: AssetClass | None = None
    shares: Decimal | None = None
    price: Decimal | None = None

    # details
    account_type: str | None = None
    original_amount: Decimal | None = None
    original_currency: str | None = None
    fx_rate: Decimal | None = None

    counterparty_name: str | None = None
    counterparty_iban: str | None = None
    payment_reference: str | None = None
    mcc_code: str | None = None
