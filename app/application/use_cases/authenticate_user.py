from app.domain.exceptions import AuthenticationError, ValidationError
from app.domain.ports.user_account_repository import UserAccountRepository
from app.application.ports import PasswordHasher, TokenProvider
from app.application.dto.auth_dto import AuthRequest, AuthResult


class AuthenticateUserUseCase:
    """Valida credenciales y emite un token de acceso (JWT)."""

    def __init__(self, users: UserAccountRepository, hasher: PasswordHasher, tokens: TokenProvider):
        self._users = users
        self._hasher = hasher
        self._tokens = tokens
    # Nota: el token JWT se emite aunque el usuario no tenga permisos para nada (ej. cliente sin permiso de mensajes).
    def execute(self, req: AuthRequest) -> AuthResult:
        if not req.username or not req.password:
            raise ValidationError("Usuario y contraseña son obligatorios.")
        # Buscamos el usuario por username (único) y verificamos el hash de la contraseña.
        user = self._users.find_by_username(req.username)
        # Verificamos el hash siempre que haya usuario; mensaje genérico para no
        # revelar si el usuario existe (defensa contra enumeración de cuentas).
        if user is None or not self._hasher.verify(req.password, user.password):
            raise AuthenticationError("Nombre de usuario o contraseña incorrectos.")
        # Emitimos un JWT con el id_user como subject y el rol como claim.
        token = self._tokens.issue(subject=str(user.id_user), claims={"role": user.role})
        return AuthResult(id_user=user.id_user, username=user.username, role=user.role, token=token)
