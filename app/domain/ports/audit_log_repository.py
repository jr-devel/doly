from abc import ABC, abstractmethod
from app.domain.entities.AuditLog import AuditLog

class AuditLogRepository(ABC):
    """Puerto: contrato para escribir en la bitácora. No permite cambiar ni borrar."""
    @abstractmethod
    def add(self, entry: AuditLog) -> None:
        ...
