from app.core.dtos.parsed_transaction import ParsedTransaction
from app.core.models.transaction import Transaction
from app.core.models.transaction_import import TransactionImport
from sqlalchemy.orm import Session


class TransactionImportRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def save_import(
        self,
        source: str,
        filename: str,
        transactions: list[ParsedTransaction],
    ) -> int:
        import_record = TransactionImport(
            source=source,
            filename=filename,
        )

        try:
            self.db.add(import_record)
            self.db.flush()

            transaction_models = [
                Transaction(
                    import_id=import_record.id,
                    datetime=item.datetime,
                    category=item.category,
                    type=item.type,
                    name=item.name,
                    symbol=item.symbol,
                    amount=item.amount,
                    fee=item.fee,
                    tax=item.tax,
                    currency=item.currency,
                    description=item.description,
                )
                for item in transactions
            ]

            self.db.add_all(transaction_models)
            self.db.commit()

            return len(transaction_models)

        except Exception:
            self.db.rollback()
            raise
