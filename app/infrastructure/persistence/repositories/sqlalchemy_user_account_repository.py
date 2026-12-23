from typing import Optional
from sqlalchemy import text
from app.domain.entities.UserAccount import UserAccount
from app.domain.ports.user_account_repository import UserAccountRepository
from app.infrastructure.persistence.database import db
from app.infrastructure.persistence.orm.UserAccount import UserAccount as UserORM
from app.infrastructure.persistence.repositories import mappers

class SqlAlchemyUserAccountRepository(UserAccountRepository):
    def add(self, user: UserAccount) -> UserAccount:
        orm = mappers.user_to_orm(user) # convierte la entidad de dominio a un ORM de SQLAlchemy
        db.session.add(orm)
        db.session.flush() # para obtener el id_user generado por la base de datos sin cerrar la transacción
        return mappers.user_to_entity(orm) # convierte el ORM de vuelta a la entidad de dominio, ahora con id_user asignado

    def find_by_username(self, username: str) -> Optional[UserAccount]:
        orm = UserORM.query.filter_by(username=username).first()
        return mappers.user_to_entity(orm) if orm else None
    
    def find_by_id(self, id_user: int) -> Optional[UserAccount]:
        orm = db.session.get(UserORM, id_user)
        return mappers.user_to_entity(orm) if orm else None

    def exists_username(self, username: str) -> bool:
        return db.session.query(
            UserORM.query.filter_by(username=username).exists()
        ).scalar()

    def lock_and_exists_role(self, role: str) -> bool:
        # Sin el bloqueo, dos ejecuciones a la vez verían cero cuentas y crearían dos.
        # Se libera al confirmar o revertir; mientras tanto se puede seguir leyendo.
        db.session.execute(text("LOCK TABLE useraccount IN SHARE ROW EXCLUSIVE MODE"))
        return db.session.query(UserORM.query.filter_by(role=role).exists()).scalar()
