from dataclasses import dataclass
from typing import Optional
from datetime import date

@dataclass
class Resource:
    id_resource: Optional[int] = None
    economic_code: Optional[str] = None
    resource_type_id: Optional[int] = None
    sub_resource_type_id: Optional[int] = None
    last_maintenance: Optional[date] = None