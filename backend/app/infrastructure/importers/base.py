from abc import ABC, abstractmethod
from typing import TextIO

from app.core.dtos.parsed_transaction_dto import ParsedTransactionDto


class BaseImporter(ABC):
    @abstractmethod
    def parse(self, file: TextIO) -> list[ParsedTransactionDto]:
        raise NotImplementedError
