"""Puertos de servicios de aplicación. Permiten que los casos de uso pidan
'hashear una contraseña' o 'emitir un token' sin conocer la librería concreta."""
from abc import ABC, abstractmethod

class PasswordHasher(ABC):
    """Este puerto abstrae el servicio de hashing de contraseñas. El caso de uso no sabe qué librería se usa (ej. bcrypt, argon2, etc.) ni cómo se configura (ej. rounds, salt, etc.). 
    Solo sabe que puede pedir un hash y verificarlo"""
    # El método hash() recibe una contraseña en texto plano y devuelve su hash seguro para almacenar en la base de datos.
    @abstractmethod
    def hash(self, plain: str) -> str: ...
    # El método verify() compara una contraseña en texto plano con un hash almacenado, devolviendo True si coinciden. 
    # Es importante que este método se ejecute incluso si el usuario no existe (con un hash falso), para evitar ataques de enumeración de cuentas.
    @abstractmethod
    def verify(self, plain: str, hashed: str) -> bool: ...

class TokenProvider(ABC):
    """Este puerto abstrae el servicio de emisión de tokens de acceso (ej. JWT). El caso de uso no sabe qué librería se usa ni cómo se configuran los tokens (ej. expiración, algoritmo, claims, etc.). Solo sabe que puede pedir un token con un subject y claims, y eventualmente decodificarlo."""
    # El método issue() emite un token JWT con un subject (ej. id_user) y claims (ej. rol).
    @abstractmethod
    def issue(self, subject: str, claims: dict) -> str: ...
    # El método decode() no es necesario para la autenticación (solo se verifica el token), pero lo incluimos para casos futuros donde sí queramos extraer claims del token.
    @abstractmethod
    def decode(self, token: str) -> dict: ...

class UnitOfWork(ABC):
    """Controla la transacción desde la capa de aplicación.
    El caso de uso decide cuándo confirmar o revertir todo el conjunto."""
    @abstractmethod
    def commit(self) -> None: ...
    @abstractmethod
    def rollback(self) -> None: ...
    # El método flush() es un "commit parcial" que persiste los cambios pero no cierra la transacción, 
    # permitiendo seguir haciendo cambios y luego decidir si confirmar o revertir todo al final. 
    # Es útil para obtener los IDs generados por la base de datos (ej. persona.id_persona) antes de crear entidades relacionadas (ej. UserAccount).
    @abstractmethod
    def flush(self) -> None: ...
