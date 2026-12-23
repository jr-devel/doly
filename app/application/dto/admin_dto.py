from dataclasses import dataclass, field
from datetime import date, datetime
from typing import List

from app.application.dto.auth_dto import _EMAIL_RE, _USERNAME_RE


@dataclass
class CreateFirstAdminRequest:
    full_name: str
    birth_date: str
    email: str
    phone: str
    username: str
    password: str = field(repr=False)  # nunca aparece en un registro ni en un error

    def validate(self) -> List[str]:
        """Devuelve la lista de errores. Vacía = válido."""
        e: List[str] = []
        if not 3 <= len(self.full_name) <= 100:
            e.append("El nombre completo debe tener entre 3 y 100 caracteres.")
        try:
            if datetime.strptime(self.birth_date, '%Y-%m-%d').date() > date.today():
                e.append("La fecha de nacimiento no puede ser en el futuro.")
        except ValueError:
            e.append("La fecha de nacimiento no es válida. Usa el formato AAAA-MM-DD.")
        if len(self.email) > 100 or not _EMAIL_RE.match(self.email):
            e.append("El correo electrónico no es válido.")
        if not 7 <= len(self.phone) <= 15:
            e.append("El número de teléfono debe tener entre 7 y 15 caracteres.")
        if not 4 <= len(self.username) <= 30 or not _USERNAME_RE.match(self.username):
            e.append("El nombre de usuario debe tener entre 4 y 30 caracteres (solo letras, números y _).")
        # RS-001: la longitud protege más que obligar a mezclar símbolos.
        if not 12 <= len(self.password) <= 128:
            e.append("La contraseña debe tener entre 12 y 128 caracteres.")
        elif any(x and x.lower() in self.password.lower() for x in (self.username, self.email)):
            e.append("La contraseña no puede contener el usuario ni el correo.")
        return e
