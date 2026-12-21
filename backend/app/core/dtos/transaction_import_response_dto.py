from pydantic import BaseModel


class TransactionImportResponseDto(BaseModel):
    imported_count: int
    message: str
