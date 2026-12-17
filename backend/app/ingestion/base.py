from abc import ABC, abstractmethod
from app.models import IngestedMessage


class IngestionAdapter(ABC):
    @abstractmethod
    def fetch(self) -> list[IngestedMessage]:
        ...
