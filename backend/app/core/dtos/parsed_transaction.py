from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType


@dataclass
class ParsedTransaction:
    datetime: datetime
    category: TransactionCategory
    type: TransactionType
    name: str | None = None
    symbol: str | None = None
    amount: Decimal | None = None
    fee: Decimal | None = None
    tax: Decimal | None = None
    currency: str | None = None

    description: str | None = None
