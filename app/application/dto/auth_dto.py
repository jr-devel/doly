import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List

# El registro es público: solo crea clientes. Los demás roles se asignan por invitación (RN-023, RS-009).
PUBLIC_ROLES = ['client']
_EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
_USERNAME_RE = re.compile(r'^[A-Za-z0-9_]+$')
_PASSWORD_SAFE_RE = re.compile(r"^[^'\";\\<>]*$")

@dataclass
class RegisterRequest:
    full_name: str
    birth_date: str
    email: str
    phone: str
    username: str
    password: str
    role: str

    def validate(self) -> List[str]:
        """Devuelve la lista de errores. Vacía = válido."""
        e: List[str] = []
        if not self.full_name or not (3 <= len(self.full_name) <= 100):
            e.append("El nombre completo debe tener entre 3 y 100 caracteres.")
        if not self.birth_date:
            e.append("La fecha de nacimiento es obligatoria.")
        else:
            try:
                if datetime.strptime(self.birth_date, '%Y-%m-%d').date() > datetime.now().date():
                    e.append("La fecha de nacimiento no puede ser en el futuro.")
            except ValueError:
                e.append("La fecha de nacimiento no es válida.")
        if not self.email or not _EMAIL_RE.match(self.email):
            e.append("El correo electrónico no es válido.")
        if not self.phone or not (7 <= len(self.phone) <= 15):
            e.append("El número de teléfono debe tener entre 7 y 15 caracteres.")
        if not self.username or not (3 <= len(self.username) <= 50) or not _USERNAME_RE.match(self.username):
            e.append("El nombre de usuario debe tener entre 3 y 50 caracteres (solo letras, números y _).")
        if not self.password or len(self.password) < 8:
            e.append("La contraseña debe tener al menos 8 caracteres.")
        elif not _PASSWORD_SAFE_RE.match(self.password):
            e.append("La contraseña contiene caracteres no permitidos.")
        if self.role not in PUBLIC_ROLES:
            e.append("El rol seleccionado no es válido.")
        return e

@dataclass
class AuthRequest:
    username: str
    password: str

@dataclass
class AuthResult:
    """Lo que la API devuelve tras login/registro (nunca incluye el hash)."""
    id_user: int
    username: str
    role: str
    token: Optional[str] = None
