from dataclasses import dataclass
from decimal import Decimal

from app.core.enums.asset_class import AssetClass


@dataclass
class ParsedInvenstmentTransaction:
    asset_class: AssetClass
    shares: Decimal | None = None
    price: Decimal | None = None
