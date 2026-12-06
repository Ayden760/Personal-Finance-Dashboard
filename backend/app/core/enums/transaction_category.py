from enum import Enum


class TransactionCategory(str, Enum):
    CASH = "cash"
    TRADING = "trading"
