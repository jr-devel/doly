"""Errores del dominio. No dependen de Flask ni de la base de datos.
La capa de presentación los traduce a códigos HTTP."""

class DomainError(Exception):
    """Base de todos los errores de negocio."""

class ValidationError(DomainError):
    """Datos de entrada inválidos. -> HTTP 422"""
    def __init__(self, errors):
        # El constructor recibe una lista de errores o un solo error, y los almacena como lista en self.errors. 
        # Esto permite manejar múltiples errores de validación a la vez (ej. "email inválido", "contraseña muy corta", etc.) 
        # y también facilita el logging y debugging al tener todos los mensajes en un solo atributo.
        self.errors = errors if isinstance(errors, list) else [errors]
        # El mensaje del error es la concatenación de todos los errores, para facilitar el logging y debugging.
        super().__init__("; ".join(self.errors))

class ConflictError(DomainError):
    """Recurso ya existe (email/username duplicado). -> HTTP 409"""

class AuthenticationError(DomainError):
    """Credenciales inválidas. -> HTTP 401"""

class NotFoundError(DomainError):
    """Recurso no encontrado. -> HTTP 404"""

class InvalidStateTransitionError(DomainError):
    """Intento de transición de estado no permitida. -> HTTP 409"""
