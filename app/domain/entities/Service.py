from dataclasses import dataclass
from typing import Optional
from decimal import Decimal
from datetime import datetime, time, timedelta
from enum import Enum
# Excepciones de dominio
from app.domain.exceptions import ValidationError, InvalidStateTransitionError

class ServiceStatus(Enum):
    NONE                 = ""
    CREATED              = "created"
    ASSIGNED             = "assigned"
    ON_GOING_ORIGIN      = "on going origin"
    IN_PROGRESS          = "in progress"
    ON_GOING_DESTINATION = "on going destination"
    FINISHED             = "finished"
    CANCELLED            = "cancelled"
    PROGRAMMED           = "programmed"

_ALLOWED_STATUS_TRANSITIONS = {
    ServiceStatus.CREATED:              {ServiceStatus.ASSIGNED, ServiceStatus.CANCELLED},
    ServiceStatus.ASSIGNED:             {ServiceStatus.ON_GOING_ORIGIN, ServiceStatus.CANCELLED},
    ServiceStatus.ON_GOING_ORIGIN:      {ServiceStatus.IN_PROGRESS, ServiceStatus.CANCELLED},
    ServiceStatus.IN_PROGRESS:          {ServiceStatus.ON_GOING_DESTINATION, ServiceStatus.CANCELLED},
    ServiceStatus.ON_GOING_DESTINATION: {ServiceStatus.FINISHED, ServiceStatus.CANCELLED},
    ServiceStatus.FINISHED:             set(),
    ServiceStatus.CANCELLED:            set(),
    ServiceStatus.PROGRAMMED:           {ServiceStatus.ASSIGNED, ServiceStatus.CANCELLED}
}

@dataclass
class Service:
    id_service: Optional[int]             = None
    # campos de identificación y relaciones
    service_type_id: Optional[int]        = None
    token_id: Optional[str]               = None
    client_id: Optional[int]              = None
    vehicle_id: Optional[int]             = None
    company_id: Optional[int]             = None
    operator_id: Optional[int]            = None
    resource_id: Optional[int]            = None
    evidence_id: Optional[int]            = None
    # status_id
    status: ServiceStatus                 = ServiceStatus.NONE
    # campos de costos
    service_cost: Optional[Decimal]       = None
    tax: Optional[Decimal]                = None
    # campos de fecha y hora
    service_date: Optional[datetime]      = None
    start_time: Optional[time]            = None
    end_time: Optional[time]              = None
    service_duration: Optional[timedelta] = None
    observations: Optional[str]           = None
    # campos de confirmación
    provider_confirm_arrival: bool        = False
    client_confirm_arrival: bool          = False
    provider_confirm_completion: bool     = False
    client_confirm_completion: bool       = False
    arrival_confirmation: bool            = False
    completion_confirmation: bool         = False
    # campos de calificación
    rating_attention: Optional[int]       = None
    rating_assistance: Optional[int]      = None
    rating_system: Optional[int]          = None
    # campos de auditoría
    created_at: Optional[datetime]        = None
    # otros campos
    company_base_address: Optional[str]   = None
    # comportamientos de confirmación
    def confirm_arrival_by_provider(self):    self.provider_confirm_arrival    = True
    def confirm_arrival_by_client(self):      self.client_confirm_arrival      = True
    def confirm_completion_by_provider(self): self.provider_confirm_completion = True
    def confirm_completion_by_client(self):   self.client_confirm_completion   = True
    # comportamiento de estatus
    def advance_to(self, new_status: ServiceStatus):
        if new_status not in _ALLOWED_STATUS_TRANSITIONS[self.status]:
            raise InvalidStateTransitionError(f"Cannot transition from {self.status.name} to {new_status.name}")
        self._check_guards(new_status)
        self.status = new_status
    # comportamientos de negocio
    def _check_guards(self, new_status: ServiceStatus):
        if new_status == ServiceStatus.IN_PROGRESS and not self.arrival_confirmation:
            raise InvalidStateTransitionError("Cannot start service without arrival confirmation.")
        if new_status == ServiceStatus.FINISHED and not self.completion_confirmation:
            raise InvalidStateTransitionError("Cannot finish service without completion confirmation.")
    # métodos adicionales para actualizar campos específicos
    def set_ratings(self, attention: int, assistance: int, system: int):
        if not (1 <= attention <= 5 and 1 <= assistance <= 5 and 1 <= system <= 5):
            raise ValidationError("Ratings must be between 1 and 5.")
        self.rating_attention = attention
        self.rating_assistance = assistance
        self.rating_system = system
    def update_observations(self, new_observations: str):
        if len(new_observations) > 500:
            raise ValidationError("Observations cannot exceed 500 characters.")
        self.observations = new_observations
    def reschedule(self, new_service_date: datetime):
        if new_service_date < datetime.now():
            raise ValidationError("Service date cannot be in the past.")
        self.service_date = new_service_date
    def assign(self, operator_id: int, resource_id: int, company_id: int, client_id: int, vehicle_id: int, service_type_id:int):
        self.operator_id = operator_id
        self.resource_id = resource_id
        self.company_id = company_id
        self.advance_to(ServiceStatus.ASSIGNED)
    def start(self):
        self.advance_to(ServiceStatus.ON_GOING_ORIGIN)
        self.start_time = datetime.now().time()
    def cancel(self): self.advance_to(ServiceStatus.CANCELLED)
    def depart(self): self.advance_to(ServiceStatus.ON_GOING_DESTINATION) # asumiendo que el operador confirma la salida del origen para dirigirse al destino
    def arrive(self):
        if self.client_confirm_arrival and self.provider_confirm_arrival:
            self.arrival_confirmation = True
        self.advance_to(ServiceStatus.IN_PROGRESS)
    def finish(self):
        if self.client_confirm_completion and self.provider_confirm_completion:
            self.completion_confirmation = True
        if self.start_time is None:
            raise ValidationError("Cannot finish service that has not been started.")
        self.advance_to(ServiceStatus.FINISHED)
        self.end_time = datetime.now().time()
        self.service_duration = datetime.combine(datetime.min, self.end_time) - datetime.combine(datetime.min, self.start_time)
    def __post_init__(self):
        if self.status is None or self.status == ServiceStatus.NONE:
            self.status = ServiceStatus.CREATED

if __name__ == "__main__":
    s = Service()
    print((s.status.name).center(80, '='))   # ServiceStatus.CREATED
    s.assign(1, 2, 3, 4, 5, 6)
    print((s.status.name).center(80, '='))   # ServiceStatus.ASSIGNED
    s.start()
    print((s.status.name).center(80, '='))   # ServiceStatus.ON_GOING_ORIGIN
    s.confirm_arrival_by_provider()
    print((s.status.name).center(80, '='))   # ServiceStatus.ON_GOING_ORIGIN
    s.confirm_arrival_by_client()
    print((s.status.name).center(80, '='))   # ServiceStatus.ON_GOING_ORIGIN
    s.arrive()
    print((s.status.name).center(80, '='))   # ServiceStatus.IN_PROGRESS
    s.depart()
    print((s.status.name).center(80, '='))   # ServiceStatus.ON_GOING_DESTINATION
    s.confirm_completion_by_provider()
    print((s.status.name).center(80, '='))   # ServiceStatus.ON_GOING_DESTINATION
    s.confirm_completion_by_client()
    print((s.status.name).center(80, '='))   # ServiceStatus.ON_GOING_DESTINATION
    s.finish()
    print((s.status.name).center(80, '='))   # ServiceStatus.FINISHED
    print(s)