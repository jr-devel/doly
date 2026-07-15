from dataclasses import dataclass
from typing import Optional
from decimal import Decimal
from datetime import datetime

@dataclass
class Payment:
    id_payment: Optional[int] = None
    service_id: Optional[int] = None
    client_id: Optional[int] = None
    company_id: Optional[int] = None
    payment_method: Optional[str] = None
    payment_status: Optional[str] = None
    amount: Optional[Decimal] = None
    commission: Optional[Decimal] = None
    total_transferred: Optional[Decimal] = None
    payment_date: Optional[datetime] = None