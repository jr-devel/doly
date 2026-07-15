from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class UserAccount:
    id_user: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    persona_id: Optional[int] = None