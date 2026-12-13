class ImportValidationError(Exception):
    def __init__(
        self,
        field: str,
        message: str,
        row_number: int | None = None,
    ) -> None:
        self.field = field
        self.message = message
        self.row_number = row_number
        super().__init__(message)
