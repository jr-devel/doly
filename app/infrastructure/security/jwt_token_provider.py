from datetime import datetime, timedelta, timezone
import jwt
from app.application.ports import TokenProvider
from app.domain.exceptions import AuthenticationError

class JwtTokenProvider(TokenProvider):
    """Emite/valida tokens JWT firmados (HS256). Stateless: ideal para SPA React
    y un futuro cliente móvil, ya que no depende de cookies de sesión del servidor."""
    def __init__(self, secret: str, expires_minutes: int = 60, issuer: str = "doly"):
        self._secret = secret
        self._expires = timedelta(minutes=expires_minutes)
        self._issuer = issuer

    def issue(self, subject: str, claims: dict) -> str:
        now = datetime.now(timezone.utc)
        payload = {"sub": subject, "iss": self._issuer,
                   "iat": now, "exp": now + self._expires, **claims}
        return jwt.encode(payload, self._secret, algorithm="HS256")

    def decode(self, token: str) -> dict:
        try:
            return jwt.decode(token, self._secret, algorithms=["HS256"], issuer=self._issuer)
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("La sesión expiró. Inicia sesión de nuevo.")
        except jwt.InvalidTokenError:
            raise AuthenticationError("Token inválido.")
