"""Pruebas del registro público (HZ-01) y de la clave de firma (RS-022).

Se ejecutan desde la raíz del proyecto, sin instalar nada más:

    python -m unittest app.test.test_registro_y_clave

Usan repositorios en memoria. Nunca se conectan a una base de datos.
"""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

CLAVE_DE_PRUEBA = "clave-solo-para-pruebas-automatizadas-0123456789"
CLAVE_PUBLICADA = "dev-only-change-me"

import jwt

import app as app_module
from app import create_app
from app.application.ports import UnitOfWork
from app.domain.ports.client_repository import ClientRepository
from app.domain.ports.persona_repository import PersonaRepository
from app.domain.ports.user_account_repository import UserAccountRepository

ROLES_INTERNOS = ["employee", "company_admin", "sys_admin", "audit_admin", "support_staff"]


def datos(**cambios):
    base = {"full_name": "Ana Ejemplo", "birth_date": "1990-05-17", "email": "ana@ejemplo.mx",
            "phone": "5512345678", "username": "ana_ejemplo", "password": "contrasena-larga",
            "role": "client"}
    return {**base, **cambios}


def iniciar(clave, configuracion, cargar_env=lambda: False):
    """Crea la aplicación con un entorno controlado, sin leer el .env del proyecto."""
    entorno = {k: v for k, v in os.environ.items() if k != "SECRET_KEY"}
    entorno["DATABASE_URL"] = "sqlite:///:memory:"
    if clave is not None:
        entorno["SECRET_KEY"] = clave
    with patch.dict(os.environ, entorno, clear=True), \
            patch.object(app_module, "load_dotenv", cargar_env):
        return create_app(configuracion)


class Personas(PersonaRepository):
    def __init__(self):
        self.filas = []

    def add(self, persona):
        persona.id_persona = len(self.filas) + 1
        self.filas.append(persona)
        return persona

    def find_by_email(self, email):
        return next((p for p in self.filas if p.email == email), None)

    update = delete = list_all = find_by_full_name = find_by_phone = None


class Cuentas(UserAccountRepository):
    def __init__(self):
        self.filas = []

    def add(self, user):
        user.id_user = len(self.filas) + 1
        self.filas.append(user)
        return user

    def find_by_username(self, username):
        return next((u for u in self.filas if u.username == username), None)

    def exists_username(self, username):
        return self.find_by_username(username) is not None

    find_by_id = lock_and_exists_role = None


class Clientes(ClientRepository):
    def add(self, client):
        return client


class Transaccion(UnitOfWork):
    def flush(self): ...
    def commit(self): ...
    def rollback(self): ...


class RegistroPublicoTest(unittest.TestCase):
    def setUp(self):
        self.cuentas = Cuentas()
        with patch.multiple(app_module,
                            SqlAlchemyPersonaRepository=Personas,
                            SqlAlchemyUserAccountRepository=lambda: self.cuentas,
                            SqlAlchemyClientRepository=Clientes,
                            SqlAlchemyUnitOfWork=Transaccion):
            self.http = iniciar(CLAVE_DE_PRUEBA, "testing").test_client()

    def registrar(self, **cambios):
        return self.http.post("/api/auth/register", json=datos(**cambios))

    def test_un_cliente_puede_registrarse(self):
        respuesta = self.registrar()
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.get_json()["role"], "client")

    def test_ningun_rol_interno_puede_registrarse(self):
        for rol in ROLES_INTERNOS:
            with self.subTest(rol=rol):
                respuesta = self.registrar(role=rol)
                self.assertEqual(respuesta.status_code, 422)
                self.assertEqual(respuesta.get_json()["error"], "validation_error")
                self.assertEqual(self.cuentas.filas, [])

    def test_variantes_del_rol_no_evitan_la_regla(self):
        for rol in ["SYS_ADMIN", " sys_admin ", "client,sys_admin", "", "jefe"]:
            with self.subTest(rol=rol):
                self.assertEqual(self.registrar(role=rol).status_code, 422)
                self.assertEqual(self.cuentas.filas, [])

    def test_una_cuenta_interna_existente_conserva_su_acceso(self):
        self.registrar()
        self.cuentas.filas[0].role = "sys_admin"
        respuesta = self.http.post("/api/auth/login",
                                   json={"username": "ana_ejemplo", "password": "contrasena-larga"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json()["role"], "sys_admin")


class ClaveDeFirmaTest(unittest.TestCase):
    def test_sin_clave_no_inicia_en_ningun_entorno(self):
        for configuracion in ["production", "development", "testing", "desconocido"]:
            for clave in [None, "", "   "]:
                with self.subTest(configuracion=configuracion, clave=clave):
                    with self.assertRaisesRegex(RuntimeError, "SECRET_KEY"):
                        iniciar(clave, configuracion)

    def test_la_clave_publicada_no_se_acepta(self):
        with self.assertRaisesRegex(RuntimeError, "SECRET_KEY") as error:
            iniciar(CLAVE_PUBLICADA, "production")
        self.assertNotIn(CLAVE_PUBLICADA, str(error.exception))

    def test_un_token_firmado_con_la_clave_publicada_se_rechaza(self):
        app = iniciar(CLAVE_DE_PRUEBA, "production")
        falso = jwt.encode({"sub": "1", "iss": "doly", "role": "sys_admin", "exp": 4102444800},
                           CLAVE_PUBLICADA, algorithm="HS256")
        respuesta = app.test_client().get("/api/auth/me", headers={"Authorization": f"Bearer {falso}"})
        self.assertEqual(respuesta.status_code, 401)

    def test_se_usa_la_clave_del_archivo_env(self):
        """La clave de .env se carga dentro de create_app, después de importar la configuración."""
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / ".env"
            archivo.write_text("SECRET_KEY=clave-que-viene-del-archivo-env-0123456789\n", encoding="utf-8")
            cargar = app_module.load_dotenv
            app = iniciar(None, "production", lambda: cargar(archivo))
        self.assertEqual(app.config["SECRET_KEY"], "clave-que-viene-del-archivo-env-0123456789")


if __name__ == "__main__":
    unittest.main()
