# DOMAIN
from app.domain.entities.Service import Service
from app.domain.ports.service_repository import ServiceRepository
from app.domain.exceptions import ValidationError, NotFoundError
# APPLICATION
from app.application.ports import TokenProvider, PasswordHasher, UnitOfWork
from app.application.dto.service_dto import CreateServiceRequest, CreateServiceResult
from datetime import datetime, timedelta

class CreateServiceUseCase:
    def __init__(self, services: ServiceRepository, tokens: TokenProvider, hasher: PasswordHasher, uow: UnitOfWork):
        self._services = services
        self._tokens = tokens
        self._hasher = hasher
        self._uow = uow
    
    def execute(self, req: CreateServiceRequest) -> CreateServiceResult:
        validation_errors = req.validate()
        if validation_errors:
            raise ValidationError(validation_errors)
        # Verificar que el token de acceso es válido y corresponde a un operador autorizado.
        if not self._tokens.validate(req.token):
            raise ValidationError("Token de acceso inválido o expirado.")
        # Extraer el id_user del token para asociarlo al servicio
        token_data = self._tokens.decode(req.token)
        operator_id = int(token_data.get("sub"))  # El subject del token es el id_user del operador
        # Crear la entidad de dominio Service con los datos del request y el operator_id del token
        service = Service(
            token_id=req.token,
            created_at=datetime.utcnow(),
            client_id=req.client_id,
            vehicle_id=req.vehicle_id,
            company_id=req.company_id,
            operator_id=operator_id,
            resource_id=req.resource_id,
            status_id=1,  # Asumimos que el nuevo servicio inicia con status "pendiente" (id=1)
            evidence_id=None,
            company_base_address=req.company_base_address,
            service_cost=req.service_cost,
            tax=req.tax,
            service_date=req.service_date,
            start_time=None,
            end_time=None,
            service_duration=None,
            observations=req.observations,
            arrival_confirmation=False,
            completion_confirmation=False,
            rating_attention=None,
            rating_assistance=None,
            rating_system=None,
            service_type_id=req.service_type_id
        )
        # Guardar el servicio en el repositorio
        self._services.add(service)
        self._uow.commit()  # Confirmar la transacción para persistir el servicio
        # Devolver el resultado
        return CreateServiceResult(service_id=service.id_service)