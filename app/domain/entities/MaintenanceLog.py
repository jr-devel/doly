from dataclasses import dataclass
from typing import Optional
from datetime import date

@dataclass
class MaintenanceLog:
    id_maintenance: Optional[int] = None
    resource_id: Optional[int] = None
    maintenance_date: Optional[date] = None
    description: Optional[str] = None
    performed_by: Optional[str] = None
