from datetime import datetime as DateTimeValue
from typing import TYPE_CHECKING

from app.core.models.base import Base

if TYPE_CHECKING:
    from app.core.models.transaction import Transaction
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship


class TransactionImport(Base):
    __tablename__ = "transaction_imports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    source: Mapped[str] = mapped_column(String(100), nullable=False)
    filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    imported_at: Mapped[DateTimeValue] = mapped_column(
        DateTime,
        nullable=False,
        default=DateTimeValue.now,
    )

    transactions: Mapped[list["Transaction"]] = relationship(
        "Transaction",
        back_populates="import_record",
    )
