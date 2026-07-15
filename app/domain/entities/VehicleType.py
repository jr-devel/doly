from dataclasses import dataclass
from typing import Optional

@dataclass
class VehicleType:
    id_vehicle_type: Optional[int] = None
    name: Optional[str] = None