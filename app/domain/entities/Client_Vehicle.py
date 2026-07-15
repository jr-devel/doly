from dataclasses import dataclass
from typing import Optional


@dataclass
class Client_Vehicle:
    id_client_vehicle: Optional[int] = None
    client_id: Optional[int] = None
    vehicle_id: Optional[int] = None