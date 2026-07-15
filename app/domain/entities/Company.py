from dataclasses import dataclass
from typing import Optional
from decimal import Decimal

@dataclass
class Company:
    id_company: Optional[int] = None
    legal_name: Optional[str] = None
    common_name: Optional[str] = None
    total_services: Optional[int] = None
    total_assistances: Optional[int] = None
    fiscal_address: Optional[str] = None
    base_address: Optional[str] = None
    rating_avg: Optional[Decimal] = None