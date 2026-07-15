from dataclasses import dataclass
from typing import Optional

@dataclass
class EmployeeType:
    id_employee_type: Optional[int] = None
    name: Optional[str] = None