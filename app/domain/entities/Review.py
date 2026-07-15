from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Review:
    id_review: Optional[int] = None
    service_id: Optional[int] = None
    reviewer_id: Optional[int] = None
    review_type: Optional[str] = None
    rating: Optional[int] = None
    comment: Optional[str] = None
    review_date: Optional[datetime] = None