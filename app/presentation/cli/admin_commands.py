"""Comandos del servidor. Se ejecutan con `flask <comando>`; no tienen ruta en la API."""
import click
from sqlalchemy.exc import SQLAlchemyError

from app.application.dto.admin_dto import CreateFirstAdminRequest
from app.application.use_cases.create_first_admin import CreateFirstAdminUseCase
from app.domain.exceptions import DomainError, ValidationError


def create_first_admin_command(use_case: CreateFirstAdminUseCase) -> click.Command:
    @click.command("create-first-admin")
    def command():
        """Crea al primer administrador. Falla si ya existe uno."""
        # Los datos se preguntan y no se aceptan como opciones: así la contraseña
        # no queda en el historial de la terminal ni en los registros de Heroku.
        req = CreateFirstAdminRequest(
            full_name=click.prompt("Nombre completo").strip(),
            birth_date=click.prompt("Fecha de nacimiento (AAAA-MM-DD)").strip(),
            email=click.prompt("Correo").strip().lower(),
            phone=click.prompt("Teléfono").strip(),
            username=click.prompt("Usuario").strip(),
            password=click.prompt("Contraseña (12 caracteres o más)", hide_input=True,
                                  confirmation_prompt="Repite la contraseña"),
        )
        click.confirm(f"¿Crear a «{req.username}» como administrador?", abort=True)
        try:
            result = use_case.execute(req)
        except ValidationError as e:
            raise click.ClickException("\n  - ".join(["Datos inválidos:", *e.errors]))
        except DomainError as e:
            raise click.ClickException(str(e))
        except SQLAlchemyError as e:
            # El detalle de SQLAlchemy incluye los datos enviados, también la huella de la contraseña.
            raise click.ClickException(f"La base de datos rechazó la operación ({type(e).__name__}). No se creó nada.")
        click.echo(f"Administrador creado: {result.username} (cuenta {result.id_user}).")
    return command
