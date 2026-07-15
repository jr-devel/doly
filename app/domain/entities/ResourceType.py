from dataclasses import dataclass
from typing import Optional


@dataclass
class ResourceType:
    id_resource_type: Optional[int] = None
    name: Optional[str] = None