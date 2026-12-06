from decimal import Decimal
from typing import TYPE_CHECKING

from app.core.enums.asset_class import AssetClass
from app.core.models.base import Base
from sqlalchemy import Enum, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.core.models.transaction import Transaction


class InvestmentTransaction(Base):
    __tablename__ = "investment_transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    transaction_id: Mapped[int] = mapped_column(
        ForeignKey("transactions.id"),
        unique=True,
        nullable=False,
    )

    transactions: Mapped[list["Transaction"]] = relationship(
        "Transaction",
        back_populates="import_record",
    )

    asset_class: Mapped[AssetClass | None] = mapped_column(
        Enum(AssetClass), nullable=True
    )

    shares: Mapped[Decimal | None] = mapped_column(Numeric(20, 8), nullable=True)

    price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8), nullable=True)
