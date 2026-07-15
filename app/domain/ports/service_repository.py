from abc import ABC, abstractmethod
from typing import Optional
from app.domain.entities.Service import Service

class ServiceRepository(ABC):
    """Puerto: contrato de persistencia para Service."""

    @abstractmethod
    def add(self, service: Service) -> Optional[Service]:
        """Persiste un Service y devuelve la entidad con id asignado."""
        ...
    @abstractmethod
    def update(self, service: Service) -> Optional[Service]:
        """Actualiza un Service existente y devuelve la entidad actualizada."""
        ...
    @abstractmethod
    def delete(self, id_service: int) -> None:
        """Elimina un Service por su ID."""
        ...
    @abstractmethod
    def list_all(self) -> list[Service]:
        """Devuelve una lista de todos los Services."""
        ...
    @abstractmethod
    def find_by_id(self, id_service: int) -> Optional[Service]:
        """Busca un Service por su ID. Devuelve None si no existe."""
        ...
    @abstractmethod
    def find_by_token(self, token: str) -> Optional[Service]:
        """Busca un Service por su token de acceso. Devuelve None si no existe."""
        ...
    @abstractmethod
    def exists_token(self, token: str) -> bool:
        """Verifica si existe un Service con el token de acceso dado. Devuelve True o False."""
        ...