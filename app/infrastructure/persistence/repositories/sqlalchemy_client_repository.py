from app.domain.entities.Client import Client
from app.domain.ports.client_repository import ClientRepository
from app.infrastructure.persistence.database import db
from app.infrastructure.persistence.repositories import mappers

class SqlAlchemyClientRepository(ClientRepository):
    def add(self, client: Client) -> Client:
        orm = mappers.client_to_orm(client)
        db.session.add(orm)
        db.session.flush()
        return mappers.client_to_entity(orm)
