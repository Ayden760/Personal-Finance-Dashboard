from pydantic import BaseModel


class TransactionImportResponse(BaseModel):
    imported_count: int
    message: str
