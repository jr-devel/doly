from app.application.ports import UnitOfWork
from app.infrastructure.persistence.database import db

class SqlAlchemyUnitOfWork(UnitOfWork):
    """Adaptador de UnitOfWork sobre la sesión request-scoped de Flask-SQLAlchemy."""
    def commit(self) -> None:
        db.session.commit()
    def rollback(self) -> None:
        db.session.rollback()
    def flush(self) -> None:
        db.session.flush()
