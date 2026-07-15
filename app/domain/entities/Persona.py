from dataclasses import dataclass
from typing import Optional
from datetime import date

@dataclass
class Persona:
    id_persona: Optional[int] = None
    full_name: Optional[str] = None
    birth_date: Optional[date] = None
    email: Optional[str] = None
    phone: Optional[str] = None