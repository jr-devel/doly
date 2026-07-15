from abc import ABC, abstractmethod
from typing import Optional
from app.domain.entities.Persona import Persona

class PersonaRepository(ABC):
    """Puerto: contrato de persistencia para Persona."""

    @abstractmethod
    def add(self, persona: Persona) -> Persona:
        """Persiste una Persona y devuelve la entidad con id asignado."""
    @abstractmethod
    def update(self, persona: Persona) -> Persona:
        """Actualiza una Persona existente y devuelve la entidad actualizada."""
        ...
    @abstractmethod
    def delete(self, id_persona: int) -> None:
        """Elimina una Persona por su ID."""
        ...
    @abstractmethod
    def list_all(self) -> list[Persona]:
        """Devuelve una lista de todas las Personas."""
        ...
    @abstractmethod
    def find_by_full_name(self, full_name: str) -> list[Persona]:
        """Busca Personas por su nombre completo (o parte de él). Devuelve una lista, que puede estar vacía."""
        ...
    @abstractmethod
    def find_by_email(self, email: str) -> Optional[Persona]:
        """Busca una Persona por su correo electrónico. Devuelve None si no existe."""
        ...
    @abstractmethod
    def find_by_phone(self, phone: str) -> Optional[Persona]:
        """Busca una Persona por su número de teléfono. Devuelve None si no existe."""
        ...