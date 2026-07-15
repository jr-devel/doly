"""Traducen entre modelos ORM (SQLAlchemy) y entidades de dominio (dataclasses).
Mantienen el dominio ignorante de la base de datos."""
# DOMAIN: importamos las entidades de dominio para hacer las conversiones.
from app.domain.entities.Persona import Persona as PersonaEntity
from app.domain.entities.UserAccount import UserAccount as UserEntity
from app.domain.entities.Client import Client as ClientEntity
from app.domain.entities.Service import Service as ServiceEntity
# PERSISTENCE: importamos los modelos ORM de SQLAlchemy para hacer las conversiones.
from app.infrastructure.persistence.orm.Persona import Persona as PersonaORM
from app.infrastructure.persistence.orm.UserAccount import UserAccount as UserORM
from app.infrastructure.persistence.orm.Client import Client as ClientORM
from app.infrastructure.persistence.orm.Service import Service as ServiceORM


def persona_to_orm(e: PersonaEntity) -> PersonaORM:
    return PersonaORM(id_persona=e.id_persona, full_name=e.full_name,
                      birth_date=e.birth_date, email=e.email, phone=e.phone)

def persona_to_entity(o: PersonaORM) -> PersonaEntity:
    return PersonaEntity(id_persona=o.id_persona, full_name=o.full_name,
                         birth_date=o.birth_date, email=o.email, phone=o.phone)

def user_to_orm(e: UserEntity) -> UserORM:
    return UserORM(id_user=e.id_user, username=e.username, password=e.password,
                   role=e.role, persona_id=e.persona_id)

def user_to_entity(o: UserORM) -> UserEntity:
    return UserEntity(id_user=o.id_user, username=o.username, password=o.password,
                      role=o.role, created_at=o.created_at, updated_at=o.updated_at,
                      persona_id=o.persona_id)

def client_to_orm(e: ClientEntity) -> ClientORM:
    return ClientORM(id_client=e.id_client, user_id=e.user_id, ine=e.ine,
                     client_type=e.client_type, license_number=e.license_number,
                     message_permission=e.message_permission, terms_agreement=e.terms_agreement)

def client_to_entity(o: ClientORM) -> ClientEntity:
    return ClientEntity(id_client=o.id_client, user_id=o.user_id, ine=o.ine,
                        client_type=o.client_type, license_number=o.license_number,
                        message_permission=o.message_permission, terms_agreement=o.terms_agreement)

def service_to_orm(e: ServiceEntity) -> ServiceORM:
    orm = ServiceORM(id_service=e.id_service, token_id=e.token_id, created_at=e.created_at, client_id=e.client_id, vehicle_id=e.vehicle_id, company_id=e.company_id,
                      operator_id=e.operator_id, resource_id=e.resource_id, status_id=e.status_id, evidence_id=e.evidence_id, company_base_address=e.company_base_address,
                      service_cost=e.service_cost, tax=e.tax, service_date=e.service_date, start_time=e.start_time, end_time=e.end_time, service_duration=e.service_duration,
                      observations=e.observations, arrival_confirmation=e.arrival_confirmation, completion_confirmation=e.completion_confirmation,
                      rating_attention=e.rating_attention, rating_assistance=e.rating_assistance, rating_system=e.rating_system, service_type_id=e.service_type_id,)
    orm.status_id = StatusResolver.to_id(e.status)
    return orm

def service_to_entity(o: ServiceORM) -> ServiceEntity:
    orm = ServiceEntity(id_service=o.id_service, token_id=o.token_id, created_at=o.created_at, client_id=o.client_id, vehicle_id=o.vehicle_id, company_id=o.company_id,
                      operator_id=o.operator_id, resource_id=o.resource_id, status_id=o.status_id, evidence_id=o.evidence_id, company_base_address=o.company_base_address,
                      service_cost=o.service_cost, tax=o.tax, service_date=o.service_date, start_time=o.start_time, end_time=o.end_time, service_duration=o.service_duration,
                      observations=o.observations, arrival_confirmation=o.arrival_confirmation, completion_confirmation=o.completion_confirmation,
                      rating_attention=o.rating_attention, rating_assistance=o.rating_assistance, rating_system=o.rating_system, service_type_id=o.service_type_id,)
    orm.status = StatusResolver.to_status(o.status_id)
    return orm