from dataclasses import dataclass
from typing import Optional

@dataclass
class Status:
    id_status: Optional[int] = None
    name: Optional[str] = None