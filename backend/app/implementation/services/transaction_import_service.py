class TransactionImportService:
    def __init__(self, importer, repository):
        self.importer = importer
        self.repository = repository

    def import_csv(self, file, filename: str) -> int:
        (
            parsed_transactions,
            parsed_investment_transactions,
            parsed_transaction_details,
        ) = self.importer.parse(file)

        return self.repository.save_import(
            source="TradeRepublic",
            filename=filename,
            transactions=parsed_transactions,
            investment_transactions=parsed_investment_transactions,
            transaction_details=parsed_transaction_details,
        )
