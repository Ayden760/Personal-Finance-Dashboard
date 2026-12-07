from typing import Annotated

from app.implementation.services.transaction_import_service import (
    TransactionImportService,
)
from app.infrastructure.database import get_db
from app.infrastructure.importers.trade_republic import TradeRepublicImporter
from app.infrastructure.repositories.transaction_import_repository import (
    TransactionImportRepository,
)
from fastapi import Depends
from sqlalchemy.orm import Session


def get_transaction_import_service(
    db: Annotated[Session, Depends(get_db)],
) -> TransactionImportService:
    return TransactionImportService(
        importer=TradeRepublicImporter(),
        repository=TransactionImportRepository(db),
    )


TransactionImportServiceDependency = Annotated[
    TransactionImportService,
    Depends(get_transaction_import_service),
]
