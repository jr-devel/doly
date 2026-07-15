from dataclasses import dataclass
from typing import Optional

@dataclass
class Settings:
    id_setting: Optional[int] = None
    company_id: Optional[int] = None
    setting_key: Optional[str] = None
    setting_value: Optional[str] = None
