# DOMAIN
from app.domain.entities.Service import Service
from app.domain.ports.service_repository import ServiceRepository
# PERSISTENCE
from app.infrastructure.persistence.repositories import mappers
from app.infrastructure.persistence.database import db
# EXCEPTIONS
from app.domain.exceptions import NotFoundError

class SqlAlchemyServiceRepository(ServiceRepository):
    def add(self, service: Service) -> Service:
        orm = mappers.service_to_orm(service)
        db.session.add(orm)
        db.session.flush()
        return mappers.service_to_entity(orm)

    def update(self, service: Service) -> Service:
        orm = db.session.get(mappers.ServiceORM, service.id_service)
        if not orm:
            raise NotFoundError(f"Service with id {service.id_service} not found")
        # campos del ORM con valores de ENTIDAD de dominio (excepto id_service, que no se actualiza)
        orm.token_id = service.token_id
        orm.created_at = service.created_at
        orm.client_id = service.client_id
        orm.vehicle_id = service.vehicle_id
        orm.company_id = service.company_id
        orm.operator_id = service.operator_id
        orm.resource_id = service.resource_id
        orm.status_id = service.status_id
        orm.evidence_id = service.evidence_id
        orm.company_base_address = service.company_base_address
        orm.service_cost = service.service_cost
        orm.tax = service.tax
        orm.service_date = service.service_date
        orm.start_time = service.start_time
        orm.end_time = service.end_time
        orm.service_duration = service.service_duration
        orm.observations = service.observations
        orm.arrival_confirmation = service.arrival_confirmation
        orm.completion_confirmation = service.completion_confirmation
        orm.rating_attention = service.rating_attention
        orm.rating_assistance = service.rating_assistance
        orm.rating_system = service.rating_system
        orm.service_type_id = service.service_type_id
        db.session.flush()
        return mappers.service_to_entity(orm)
    
    def delete(self, id_service: int) -> None:
        orm = db.session.get(mappers.ServiceORM, id_service)
        if orm:
            db.session.delete(orm)
            db.session.flush()
    
    def list_all(self) -> list[Service]:
        orms = mappers.ServiceORM.query.all()
        return [mappers.service_to_entity(orm) for orm in orms]
    
    def find_by_id(self, id_service: int) -> Service:
        orm = db.session.get(mappers.ServiceORM, id_service)
        return mappers.service_to_entity(orm) if orm else None
    
    def find_by_token(self, token: str) -> Service:
        orm = mappers.ServiceORM.query.filter_by(token_id=token).first()
        return mappers.service_to_entity(orm) if orm else None
    
    def exists_token(self, token: str) -> bool:
        return db.session.query(
            db.exists().where(mappers.ServiceORM.token_id == token)
        ).scalar()