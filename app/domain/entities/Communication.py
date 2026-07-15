from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Communication:
    id_communication: Optional[int] = None
    service_id: Optional[int] = None
    sender_id: Optional[int] = None
    receiver_id: Optional[int] = None
    message: Optional[str] = None
    call: Optional[bool] = None
    timestamp: Optional[datetime] = None
    sender_role: Optional[str] = None
    receiver_role: Optional[str] = None