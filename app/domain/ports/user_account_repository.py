from abc import ABC, abstractmethod
from typing import Optional
from app.domain.entities.UserAccount import UserAccount

class UserAccountRepository(ABC):
    """Puerto: contrato de persistencia para UserAccount."""
    @abstractmethod
    def add(self, user: UserAccount) -> UserAccount:
        ...
    @abstractmethod
    def find_by_username(self, username: str) -> Optional[UserAccount]:
        ...
    @abstractmethod
    def exists_username(self, username: str) -> bool:
        ...
    @abstractmethod
    def find_by_id(self, id_user: int) -> Optional[UserAccount]:
        """Busca una Cuenta de Usuario por su ID. Devuelve None si no existe."""
        ...
    @abstractmethod
    def lock_and_exists_role(self, role: str) -> bool:
        """Impide altas simultáneas hasta cerrar la transacción e indica si ya hay una cuenta con ese rol."""
        ...