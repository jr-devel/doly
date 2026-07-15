from app.domain.entities.Service import ServiceStatus
from app.infrastructure.persistence.orm.Status import Status as StatusORM

class StatusResolver:
    """Clase auxiliar para resolver el id_status a partir del nombre del estado."""
    _name_to_id = None
    _id_to_name = None
    # Carga los estados desde la base de datos y construye los diccionarios de mapeo.
    @classmethod
    def _load(cls):
        rows = StatusORM.query.all()
        cls._name_to_id = {row.name: row.id_status for row in rows}
        cls._id_to_name = {row.id_status: row.name for row in rows}
    @classmethod
    def to_id(cls, name: str) -> int:
        if cls._name_to_id is None: cls._load()
        try:
            return cls._name_to_id[status.value]
        except KeyError:
            raise LookupError(f"Unknown status value: {status.value}")
    @classmethod
    def to_status(cls, id_status: int) -> ServiceStatus:
        if cls._id_to_name is None: cls._load()
        try:
            name = cls._id_to_name.get(id_status)
            return ServiceStatus(name) if name else ServiceStatus.CREATED
        except KeyError:
            raise LookupError(f"Unknown status id: {id_status}")