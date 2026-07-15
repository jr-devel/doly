from abc import ABC, abstractmethod
from app.domain.entities.Client import Client

class ClientRepository(ABC):
    """Puerto: contrato de persistencia para Client."""

    @abstractmethod
    def add(self, client: Client) -> Client:
        ...
