from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Evidence:
    id_evidence: Optional[int] = None
    user_id: Optional[int] = None
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    process: Optional[str] = None
    upload_date: Optional[datetime] = None