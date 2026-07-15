from dataclasses import dataclass
from typing import Optional
from decimal import Decimal
from datetime import date

@dataclass
class Discount:
    id_discount: Optional[int] = None
    code: Optional[str] = None
    description: Optional[str] = None
    percentage: Optional[Decimal] = None
    valid_from: Optional[date] = None
    valid_to: Optional[date] = None
    active: Optional[bool] = None
