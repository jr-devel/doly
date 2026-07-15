from dataclasses import dataclass
from typing import Optional

@dataclass
class ClientType:
    id_client_type: Optional[int] = None
    name: Optional[str] = None
