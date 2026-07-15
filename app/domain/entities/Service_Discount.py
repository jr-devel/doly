from dataclasses import dataclass
from typing import Optional

@dataclass
class Service_Discount:
    id_service_discount: Optional[int] = None
    service_id: Optional[int] = None
    discount_id: Optional[int] = None
