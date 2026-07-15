import re
from dataclasses import dataclass, field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime, time, timedelta

@dataclass
class CreateServiceRequest:
    vehicle_id: Optional[int] = None
    service_type_id: Optional[int] = None
    observations: Optional[str] = None
    arrival_confirmation: Optional[bool] = None
    completion_confirmation: Optional[bool] = None
    def validate(self) -> List[str]:
        errors = []
        if self.vehicle_id is not None and self.vehicle_id <= 0:
            errors.append("El ID del vehículo debe ser un entero positivo.")
        if self.observations is not None and len(self.observations) > 500:
            errors.append("Las observaciones no pueden exceder los 500 caracteres.")
        if self.service_date is not None and self.created_at is not None and self.service_date < self.created_at:
            errors.append("La fecha del servicio no puede ser anterior a la fecha de creación.")
        if self.arrival_confirmation is not None and not isinstance(self.arrival_confirmation, bool):
            errors.append("arrival_confirmation debe ser booleano.")
        if self.completion_confirmation is not None and not isinstance(self.completion_confirmation, bool):
            errors.append("completion_confirmation debe ser booleano.")
        return errors

@dataclass
class CreateServiceResult:
    id_service: int
    token_id: str
    status_id: int
    service_type_id: int
    created_at: datetime