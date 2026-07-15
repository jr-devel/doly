from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime

@dataclass
class AuditLog:
    id_audit: Optional[int] = None
    user_id: Optional[int] = None
    action: Optional[str] = None
    table_name: Optional[str] = None
    record_id: Optional[int] = None
    old_value: Optional[Dict[str, Any]] = None
    new_value: Optional[Dict[str, Any]] = None
    timestamp: Optional[datetime] = None
