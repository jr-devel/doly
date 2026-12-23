from app.domain.entities.AuditLog import AuditLog
from app.domain.ports.audit_log_repository import AuditLogRepository
from app.infrastructure.persistence.database import db
from app.infrastructure.persistence.orm.AuditLog import AuditLog as AuditLogORM

class SqlAlchemyAuditLogRepository(AuditLogRepository):
    def add(self, entry: AuditLog) -> None:
        db.session.add(AuditLogORM(user_id=entry.user_id, action=entry.action, table_name=entry.table_name,
                                   record_id=entry.record_id, new_value=entry.new_value))
        db.session.flush()
