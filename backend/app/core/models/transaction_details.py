from decimal import Decimal
from typing import TYPE_CHECKING

from app.core.models.base import Base
from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.core.models.transaction import Transaction


class TransactionDetails(Base):
    __tablename__ = "transaction_details"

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

    account_type: Mapped[str | None] = mapped_column(String(50), nullable=True)

    original_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 2), nullable=True
    )

    original_currency: Mapped[str | None] = mapped_column(String(3), nullable=True)

    fx_rate: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)

    external_transaction_id: Mapped[str | None] = mapped_column(
        String(150), nullable=True
    )

    counterparty_name: Mapped[str | None] = mapped_column(String(200), nullable=True)

    counterparty_iban: Mapped[str | None] = mapped_column(String(50), nullable=True)

    payment_reference: Mapped[str | None] = mapped_column(String(500), nullable=True)

    mcc_code: Mapped[str | None] = mapped_column(String(10), nullable=True)
