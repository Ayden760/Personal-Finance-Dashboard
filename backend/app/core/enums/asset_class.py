from enum import Enum


class AssetClass(str, Enum):
    __tablename__ = "investment_transactions"
    FUND = "fund"
    STOCK = "stock"
