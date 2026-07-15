from dataclasses import dataclass
from typing import Optional


@dataclass
class ServiceType:
    id_service_type: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
