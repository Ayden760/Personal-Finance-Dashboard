from app.core.models.investment_transaction import InvestmentTransaction
from app.core.models.transaction import Transaction
from app.core.models.transaction_details import TransactionDetails
from app.core.models.transaction_import import TransactionImport
from app.core.security.access_token import decode_access_token


class TransactionImportService:
    def __init__(self, importer, repository):
        self.importer = importer
        self.repository = repository

    def import_trade_republic_csv(self, file, filename: str, access_token: str) -> int:

        token_user_id = decode_access_token(access_token)
        parsed_transactions = self.importer.parse(file)
        import_record = TransactionImport(
            source="TradeRepublic",
            filename=filename,
        )

        transactions: list[Transaction] = []

        for parsed_transaction in parsed_transactions:
            transaction = Transaction(
                user_id=token_user_id,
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
                external_transaction_id=parsed_transaction.external_transaction_id,
            )
            has_investment_data = any(
                value is not None
                for value in (
                    parsed_transaction.asset_class,
                    parsed_transaction.shares,
                    parsed_transaction.price,
                )
            )

            if has_investment_data:
                transaction.investment = InvestmentTransaction(
                    asset_class=parsed_transaction.asset_class,
                    shares=parsed_transaction.shares,
                    price=parsed_transaction.price,
                )

            transaction.details = TransactionDetails(
                account_type=parsed_transaction.account_type,
                original_amount=parsed_transaction.original_amount,
                original_currency=parsed_transaction.original_currency,
                fx_rate=parsed_transaction.fx_rate,
                counterparty_name=parsed_transaction.counterparty_name,
                counterparty_iban=parsed_transaction.counterparty_iban,
                payment_reference=parsed_transaction.payment_reference,
                mcc_code=parsed_transaction.mcc_code,
            )
            transactions.append(transaction)

        return self.repository.save_import(import_record, transactions)
