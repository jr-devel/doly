from dataclasses import dataclass
from typing import Optional


@dataclass
class Employee:
    id_employee: Optional[int] = None
    user_id: Optional[int] = None
    employee_type_id: Optional[int] = None