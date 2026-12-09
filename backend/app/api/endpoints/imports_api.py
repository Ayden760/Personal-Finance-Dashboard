import io

from fastapi import APIRouter, File, UploadFile

from backend.app.api.import_dependencies import TransactionImportServiceDependency

router = APIRouter(prefix="/imports", tags=["imports"])


@router.post("/trade-republic")
def import_trade_republic(
    service: TransactionImportServiceDependency,
    file: UploadFile = File(...),
):
    text_file = io.TextIOWrapper(
        file.file,
        encoding="utf-8-sig",
        newline="",
    )

    count = service.import_csv(
        text_file,
        file.filename or "upload.csv",
    )
    return {"imported": count}
