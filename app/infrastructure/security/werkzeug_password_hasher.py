from werkzeug.security import generate_password_hash, check_password_hash
from app.application.ports import PasswordHasher

# Este adaptador implementa el puerto PasswordHasher usando la función de hashing de Werkzeug, que es segura y fácil de usar.
class WerkzeugPasswordHasher(PasswordHasher):
    def hash(self, plain: str) -> str:
        return generate_password_hash(plain)
    def verify(self, plain: str, hashed: str) -> bool:
        return check_password_hash(hashed, plain)
