from dataclasses import dataclass
from typing import Optional

@dataclass
class Client:
    id_client: Optional[int] = None
    user_id: Optional[int] = None
    ine: Optional[bool] = None
    client_type: Optional[int] = None
    license_number: Optional[str] = None
    message_permission: Optional[bool] = None
    terms_agreement: Optional[bool] = None