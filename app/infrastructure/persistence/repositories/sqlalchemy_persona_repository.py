from typing import Optional
from app.domain.entities.Persona import Persona
from app.domain.ports.persona_repository import PersonaRepository
from app.domain.exceptions import NotFoundError
from app.infrastructure.persistence.database import db
from app.infrastructure.persistence.orm.Persona import Persona as PersonaORM
from app.infrastructure.persistence.repositories import mappers


class SqlAlchemyPersonaRepository(PersonaRepository):
    """Adaptador SQLAlchemy. Implementa TODO el contrato del puerto:
    si el puerto declara un @abstractmethod, este adaptador debe definirlo
    o la clase no podrá instanciarse."""

    def add(self, persona: Persona) -> Persona:
        orm = mappers.persona_to_orm(persona)
        db.session.add(orm)
        db.session.flush()
        return mappers.persona_to_entity(orm)

    def update(self, persona: Persona) -> Persona:
        orm = db.session.get(PersonaORM, persona.id_persona)
        if orm is None:
            raise NotFoundError(f"Persona {persona.id_persona} no existe.")
        orm.full_name = persona.full_name
        orm.birth_date = persona.birth_date
        orm.email = persona.email
        orm.phone = persona.phone
        db.session.flush()
        return mappers.persona_to_entity(orm)

    def delete(self, id_persona: int) -> None:
        orm = db.session.get(PersonaORM, id_persona)
        if orm is not None:
            db.session.delete(orm)
            db.session.flush()

    def list_all(self) -> list[Persona]:
        return [mappers.persona_to_entity(o) for o in PersonaORM.query.all()]

    def find_by_full_name(self, full_name: str) -> list[Persona]:
        rows = PersonaORM.query.filter(PersonaORM.full_name.ilike(f"%{full_name}%")).all()
        return [mappers.persona_to_entity(o) for o in rows]

    def find_by_email(self, email: str) -> Optional[Persona]:
        orm = PersonaORM.query.filter_by(email=email).first()
        return mappers.persona_to_entity(orm) if orm else None

    def find_by_phone(self, phone: str) -> Optional[Persona]:
        orm = PersonaORM.query.filter_by(phone=phone).first()
        return mappers.persona_to_entity(orm) if orm else None
