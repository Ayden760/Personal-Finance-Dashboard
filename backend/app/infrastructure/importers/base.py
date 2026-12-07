from abc import ABC, abstractmethod
from typing import TextIO

from app.core.dtos.parsed_transaction import ParsedTransaction


class BaseImporter(ABC):
    @abstractmethod
    def parse(self, file: TextIO) -> list[ParsedTransaction]:
        raise NotImplementedError
