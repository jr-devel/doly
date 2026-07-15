from dataclasses import dataclass
from typing import Optional


@dataclass
class Resource_Company:
    id_resource_company: Optional[int] = None
    resource_id: Optional[int] = None
    company_id: Optional[int] = None
