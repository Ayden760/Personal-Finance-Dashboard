from datetime import datetime as DateTimeValue
from decimal import Decimal

from app.core.enums.transaction_category import TransactionCategory
from app.core.enums.transaction_type import TransactionType
from app.core.models.base import Base
from app.core.models.investment_transaction import InvestmentTransaction
from app.core.models.transaction_details import TransactionDetails
from app.core.models.transaction_import import TransactionImport
from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    import_id: Mapped[int | None] = mapped_column(
        ForeignKey("transaction_imports.id"),
        nullable=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    import_record: Mapped["TransactionImport | None"] = relationship(
        back_populates="transactions",
    )
    investment: Mapped["InvestmentTransaction | None"] = relationship(
        "InvestmentTransaction",
        back_populates="transaction",
        uselist=False,
    )
    details: Mapped["TransactionDetails | None"] = relationship(
        "TransactionDetails",
        back_populates="transaction",
        uselist=False,
    )

    datetime: Mapped[DateTimeValue] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    category: Mapped[TransactionCategory] = mapped_column(
        Enum(TransactionCategory), nullable=False
    )

    type: Mapped[TransactionType] = mapped_column(Enum(TransactionType), nullable=False)

    name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    symbol: Mapped[str | None] = mapped_column(String(50), nullable=True)

    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)

    fee: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)

    tax: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)

    currency: Mapped[str] = mapped_column(String(3), nullable=False)

    description: Mapped[str | None] = mapped_column(String(500), nullable=True)

    external_transaction_id: Mapped[str | None] = mapped_column(
        String(150), nullable=False
    )
