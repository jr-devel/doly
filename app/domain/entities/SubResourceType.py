from dataclasses import dataclass
from typing import Optional

@dataclass
class SubResourceType:
    id_sub_resource_type: Optional[int] = None
    name: Optional[str] = None
    resource_type_id: Optional[int] = None