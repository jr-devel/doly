from app.domain.entities.Persona import Persona
from app.domain.entities.UserAccount import UserAccount
from app.domain.entities.Client import Client
from app.domain.exceptions import ValidationError, ConflictError
from app.domain.ports.persona_repository import PersonaRepository
from app.domain.ports.user_account_repository import UserAccountRepository
from app.domain.ports.client_repository import ClientRepository
from app.application.ports import PasswordHasher, UnitOfWork
from app.application.dto.auth_dto import RegisterRequest, AuthResult


class RegisterUserUseCase:
    """Orquesta el alta de un usuario (Persona + UserAccount + Client si aplica)
    como UNA sola transacción. Recibe sus dependencias por inyección (DIP)."""

    def __init__(self, personas: PersonaRepository, users: UserAccountRepository,
                 clients: ClientRepository, hasher: PasswordHasher, uow: UnitOfWork):
        self._personas = personas
        self._users = users
        self._clients = clients
        self._hasher = hasher
        self._uow = uow

    def execute(self, req: RegisterRequest) -> AuthResult:
        # 1) Validación de entrada
        errors = req.validate()
        if errors:
            raise ValidationError(errors)

        # 2) Reglas de unicidad
        if self._personas.find_by_email(req.email):
            raise ConflictError("Ya existe una cuenta con ese correo.")
        if self._users.exists_username(req.username):
            raise ConflictError("El nombre de usuario ya está en uso.")

        try:
            # 3) Persona
            persona = self._personas.add(Persona(
                full_name=req.full_name, birth_date=req.birth_date,
                email=req.email, phone=req.phone,
            ))
            self._uow.flush()  # obtiene persona.id_persona sin cerrar la transacción

            # 4) UserAccount (contraseña hasheada vía puerto)
            user = self._users.add(UserAccount(
                username=req.username,
                password=self._hasher.hash(req.password),
                role=req.role,
                persona_id=persona.id_persona,
            ))
            self._uow.flush()

            # 5) Perfil específico por rol
            if req.role == 'client':
                self._clients.add(Client(
                    user_id=user.id_user, ine=False, client_type=None,
                    license_number=None, message_permission=False, terms_agreement=True,
                ))

            # 6) Confirmar TODO de una vez (el bug del commit anidado queda resuelto)
            self._uow.commit()
        except Exception:
            self._uow.rollback()
            raise

        return AuthResult(id_user=user.id_user, username=user.username, role=user.role)
