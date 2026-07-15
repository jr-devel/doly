from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Session:
    id_session: Optional[int] = None
    user_id: Optional[int] = None
    token: Optional[str] = None
    login_time: Optional[datetime] = None
    logout_time: Optional[datetime] = None
    active: Optional[bool] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    last_used_at: Optional[datetime] = None