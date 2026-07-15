from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Notification:
    id_notification: Optional[int] = None
    user_id: Optional[int] = None
    message: Optional[str] = None
    read_status: Optional[bool] = None
    created_at: Optional[datetime] = None