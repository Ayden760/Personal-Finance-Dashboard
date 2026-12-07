from app.core.dtos.parsed_investment_transaction import ParsedInvenstmentTransaction
from app.core.dtos.parsed_transaction import ParsedTransaction
from app.core.models.investment_transaction import InvestmentTransaction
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
        investment_transactions: list[ParsedInvenstmentTransaction | None],
    ) -> int:
        import_record = TransactionImport(
            source=source,
            filename=filename,
        )

        try:
            self.db.add(import_record)
            self.db.flush()

            for parsed_transaction, parsed_investment in zip(
                transactions,
                investment_transactions,
            ):
                transaction = Transaction(
                    import_id=import_record.id,
                    datetime=parsed_transaction.datetime,
                    category=parsed_transaction.category,
                    type=parsed_transaction.type,
                    name=parsed_transaction.name,
                    symbol=parsed_transaction.symbol,
                    amount=parsed_transaction.amount,
                    fee=parsed_transaction.fee,
                    tax=parsed_transaction.tax,
                    currency=parsed_transaction.currency,
                    description=parsed_transaction.description,
                )
                if parsed_investment is not None:
                    transaction.investment = InvestmentTransaction(
                        asset_class=parsed_investment.asset_class,
                        shares=parsed_investment.shares,
                        price=parsed_investment.price,
                    )

                self.db.add(transaction)

            self.db.commit()

            return len(transactions)

        except Exception:
            self.db.rollback()
            raise
