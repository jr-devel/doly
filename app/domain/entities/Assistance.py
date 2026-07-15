from dataclasses import dataclass
from typing import Optional
from decimal import Decimal

@dataclass
class Assistance:
    id_assistance: Optional[int] = None
    service_id: Optional[int] = None
    description: Optional[str] = None
    cost: Optional[Decimal] = None
    tax: Optional[Decimal] = None
