from dataclasses import dataclass
from typing import Optional
from decimal import Decimal
from datetime import datetime


@dataclass
class Invoice:
    id_invoice: Optional[int] = None
    payment_id: Optional[int] = None
    client_id: Optional[int] = None
    rfc: Optional[str] = None
    business_name: Optional[str] = None
    fiscal_address: Optional[str] = None
    total: Optional[Decimal] = None
    issue_date: Optional[datetime] = None
    pdf_path: Optional[str] = None