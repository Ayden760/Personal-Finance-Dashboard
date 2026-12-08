from dataclasses import dataclass
from decimal import Decimal


@dataclass
class ParsedTransactionDetails:
    account_type: str | None = None
    original_amount: Decimal | None = None
    original_currency: str | None = None
    fx_rate: Decimal | None = None
    external_transaction_id: str | None = None
    counterparty_name: str | None = None
    counterparty_iban: str | None = None
    payment_reference: str | None = None
    mcc_code: str | None = None
