from dataclasses import dataclass
from typing import Optional


@dataclass
class Company_Employee:
    id_company_employee: Optional[int] = None
    company_id: Optional[int] = None
    employee_id: Optional[int] = None