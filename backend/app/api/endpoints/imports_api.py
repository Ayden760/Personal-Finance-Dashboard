import io
from typing import Annotated

from app.api.import_dependencies import TransactionImportServiceDependency
from app.core.dtos.transaction_import_response_dto import TransactionImportResponseDto
from fastapi import APIRouter, File, UploadFile

router = APIRouter(prefix="/imports", tags=["imports"])


@router.post("/trade-republic", status_code=201)
def import_trade_republic(
    service: TransactionImportServiceDependency,
    file: Annotated[UploadFile, File()],
    access_token: str,
) -> TransactionImportResponseDto:
    text_file = io.TextIOWrapper(
        file.file,
        encoding="utf-8-sig",
        newline="",
    )

    count = service.import_trade_republic_csv(
        text_file,
        file.filename or "upload.csv",
        access_token,
    )
    return TransactionImportResponseDto(
        imported_count=count,
        message=(
            "No transactions were imported because they already exist."
            if count == 0
            else "Transactions imported successfully."
        ),
    )
