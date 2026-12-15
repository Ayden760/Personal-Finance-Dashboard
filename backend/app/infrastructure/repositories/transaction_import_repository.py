from app.core.models.transaction import Transaction
from app.core.models.transaction_import import TransactionImport
from sqlalchemy import or_, select
from sqlalchemy.orm import Session


class TransactionImportRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def save_import(
        self, import_record: TransactionImport, transactions: list[Transaction]
    ) -> int:

        try:
            self.db.add(import_record)
            self.db.flush()
            saved_count = 0
            seen_external_ids: set[str] = set()

            for transaction in transactions:
                external_id = transaction.external_transaction_id
                user_id = transaction.user_id
                existing = None

                if external_id:
                    if external_id in seen_external_ids:
                        continue
                    seen_external_ids.add(external_id)

                    existing = self.db.scalar(
                        select(Transaction.id).where(
                            Transaction.external_transaction_id == external_id,
                            or_(
                                # Older imports were saved without an import link.
                                Transaction.import_id.is_(None),
                                Transaction.import_record.has(
                                    TransactionImport.source == import_record.source
                                ),
                            ),
                            Transaction.user_id == user_id,
                        ),
                    )

                if existing is not None:
                    continue

                transaction.import_record = import_record
                self.db.add(transaction)
                saved_count += 1

            self.db.commit()

            return saved_count

        except Exception:
            self.db.rollback()
            raise
