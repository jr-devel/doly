from app.application.dto.admin_dto import CreateFirstAdminRequest
from app.application.dto.auth_dto import AuthResult
from app.application.ports import PasswordHasher, UnitOfWork
from app.domain.entities.AuditLog import AuditLog
from app.domain.entities.Persona import Persona
from app.domain.entities.UserAccount import UserAccount
from app.domain.exceptions import ConflictError, ValidationError
from app.domain.ports.audit_log_repository import AuditLogRepository
from app.domain.ports.persona_repository import PersonaRepository
from app.domain.ports.user_account_repository import UserAccountRepository

ADMIN_ROLE = 'sys_admin'


class CreateFirstAdminUseCase:
    """Crea al primer administrador (DEC-039). Solo funciona si todavía no hay ninguno;
    los siguientes entran por invitación. La cuenta y su registro en la bitácora
    se guardan juntos o no se guarda nada."""

    def __init__(self, personas: PersonaRepository, users: UserAccountRepository,
                 audit: AuditLogRepository, hasher: PasswordHasher, uow: UnitOfWork):
        self._personas = personas
        self._users = users
        self._audit = audit
        self._hasher = hasher
        self._uow = uow

    def execute(self, req: CreateFirstAdminRequest) -> AuthResult:
        errors = req.validate()
        if errors:
            raise ValidationError(errors)
        password_hash = self._hasher.hash(req.password)  # es lento: se calcula antes del bloqueo

        try:
            if self._users.lock_and_exists_role(ADMIN_ROLE):
                raise ConflictError("Ya existe un administrador. Este comando solo crea al primero.")
            if self._personas.find_by_email(req.email):
                raise ConflictError("Ya existe una cuenta con ese correo.")
            if self._users.exists_username(req.username):
                raise ConflictError("El nombre de usuario ya está en uso.")

            persona = self._personas.add(Persona(
                full_name=req.full_name, birth_date=req.birth_date, email=req.email, phone=req.phone))
            user = self._users.add(UserAccount(
                username=req.username, password=password_hash, role=ADMIN_ROLE, persona_id=persona.id_persona))
            self._audit.add(AuditLog(
                user_id=user.id_user, action='create_first_admin', table_name='useraccount',
                record_id=user.id_user, new_value={"role": ADMIN_ROLE, "origin": "server_command"}))
            self._uow.commit()
        except Exception:
            self._uow.rollback()
            raise

        return AuthResult(id_user=user.id_user, username=user.username, role=user.role)
