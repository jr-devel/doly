"""Pruebas del arranque seguro (RS-024) y del comando del primer administrador (DEC-039).

    python -m unittest app.test.test_arranque_y_primer_admin

Usan repositorios en memoria. Nunca se conectan a una base de datos.
"""
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from sqlalchemy.exc import IntegrityError

import app as app_module
from app import create_app
from app.domain.ports.audit_log_repository import AuditLogRepository
from app.test.test_registro_y_clave import CLAVE_DE_PRUEBA, Clientes, Cuentas, Personas, Transaccion, datos

CONTRASENA = "una frase; larga y 'segura'"


def iniciar(flask_env=None, **variables):
    quitar = ("SECRET_KEY", "FLASK_ENV", "DYNO")
    entorno = {k: v for k, v in os.environ.items() if k not in quitar}
    entorno.update(DATABASE_URL="sqlite:///:memory:", SECRET_KEY=CLAVE_DE_PRUEBA, **variables)
    if flask_env is not None:
        entorno["FLASK_ENV"] = flask_env
    with patch.dict(os.environ, entorno, clear=True), patch.object(app_module, "load_dotenv", lambda: False):
        return create_app()


class ArranqueSeguroTest(unittest.TestCase):
    def test_sin_entorno_valido_no_inicia(self):
        for valor in [None, "", "  ", "prod", "Production", "desarrollo"]:
            with self.subTest(valor=valor), self.assertRaisesRegex(RuntimeError, "FLASK_ENV"):
                iniciar(valor)

    def test_cada_entorno_usa_su_configuracion(self):
        for valor, depuracion in [("production", False), ("development", True), ("testing", False)]:
            with self.subTest(valor=valor):
                self.assertEqual(iniciar(valor).debug, depuracion)

    def test_heroku_solo_admite_produccion(self):
        for valor in ["development", "testing"]:
            with self.subTest(valor=valor), self.assertRaisesRegex(RuntimeError, "production"):
                iniciar(valor, DYNO="web.1")
        self.assertFalse(iniciar("production", DYNO="web.1").debug)


class ClavesEnPantallaTest(unittest.TestCase):
    def ejecutar(self, archivo="test_env.py", **variables):
        programa = os.path.join(os.path.dirname(os.path.abspath(__file__)), archivo)
        return subprocess.run([sys.executable, programa], env={**os.environ, "PYTHONUTF8": "1", **variables},
                              capture_output=True, text=True, encoding="utf-8", timeout=30)

    def test_el_programa_de_entorno_no_muestra_las_claves(self):
        r = self.ejecutar(SECRET_KEY="clave-falsa-123", DATABASE_URL="postgresql://u:clave-falsa-456@h/b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("definida"), 2)
        self.assertNotIn("clave-falsa", r.stdout + r.stderr)

    def test_el_programa_de_entorno_avisa_si_falta_una_clave(self):
        r = self.ejecutar(SECRET_KEY="", DATABASE_URL="postgresql://u:clave-falsa-456@h/b")
        self.assertIn("SECRET_KEY: falta", r.stdout)

    def test_el_programa_de_conexion_no_muestra_la_direccion(self):
        # La dirección está mal escrita a propósito: falla antes de usar la red.
        r = self.ejecutar("test_conn.py", DATABASE_URL="postgresq//u:clave-falsa-789@servidor-falso/b")
        self.assertIn("Error al conectar", r.stdout)
        self.assertNotRegex(r.stdout + r.stderr, "clave-falsa|servidor-falso")

    def test_la_conexion_admite_la_direccion_de_sqlalchemy(self):
        from app.test import test_conn
        with patch.dict(os.environ, DATABASE_URL="postgresql+psycopg2://u:c@h/b"), \
                patch.object(test_conn, "load_dotenv_file", lambda: True), \
                patch.object(test_conn.db, "connect", side_effect=OSError) as conectar, patch("builtins.print"):
            self.assertFalse(test_conn.check_conn())
        conectar.assert_called_once_with("postgresql://u:c@h/b")

    def test_pytest_no_ejecuta_la_conexion(self):
        from app.test import test_conn
        self.assertEqual([n for n in dir(test_conn) if n.lower().startswith("test")], [])


class CuentasConBloqueo(Cuentas):
    def lock_and_exists_role(self, role):
        return any(u.role == role for u in self.filas)


class Bitacora(AuditLogRepository):
    def __init__(self):
        self.filas, self.error = [], None

    def add(self, entry):
        if self.error:
            raise self.error
        self.filas.append(entry)


class Operacion(Transaccion):
    def __init__(self):
        self.confirmadas = self.revertidas = 0

    def commit(self):
        self.confirmadas += 1

    def rollback(self):
        self.revertidas += 1


class PrimerAdministradorTest(unittest.TestCase):
    def setUp(self):
        self.personas, self.cuentas = Personas(), CuentasConBloqueo()
        self.bitacora, self.operacion = Bitacora(), Operacion()
        with patch.multiple(app_module,
                            SqlAlchemyPersonaRepository=lambda: self.personas,
                            SqlAlchemyUserAccountRepository=lambda: self.cuentas,
                            SqlAlchemyClientRepository=Clientes,
                            SqlAlchemyAuditLogRepository=lambda: self.bitacora,
                            SqlAlchemyUnitOfWork=lambda: self.operacion):
            self.app = iniciar("testing")

    def crear(self, nombre="Ana Ejemplo", nacimiento="1990-05-17", correo="Ana@Ejemplo.mx", telefono="5512345678",
              usuario="ana_admin", contrasena=CONTRASENA, repetida=None, confirmar="y"):
        lineas = [nombre, nacimiento, correo, telefono, usuario, contrasena, repetida or contrasena, confirmar]
        return self.app.test_cli_runner().invoke(args=["create-first-admin"], input="\n".join(lineas) + "\n")

    def test_crea_al_administrador_y_lo_registra(self):
        r = self.crear()
        self.assertEqual(r.exit_code, 0, r.output)
        cuenta, registro = self.cuentas.filas[0], self.bitacora.filas[0]
        self.assertEqual((cuenta.role, self.personas.filas[0].email), ("sys_admin", "ana@ejemplo.mx"))
        self.assertEqual((registro.action, registro.user_id), ("create_first_admin", cuenta.id_user))
        self.assertEqual(self.operacion.confirmadas, 1)

    def test_la_contrasena_no_se_muestra_ni_se_guarda_en_claro(self):
        r = self.crear()
        self.assertNotIn(CONTRASENA, r.output)
        self.assertNotIn(CONTRASENA, self.cuentas.filas[0].password)
        self.assertNotIn("assword", str(self.bitacora.filas[0].new_value))

    def test_el_administrador_puede_entrar(self):
        self.crear()
        r = self.app.test_client().post("/api/auth/login", json={"username": "ana_admin", "password": CONTRASENA})
        self.assertEqual((r.status_code, r.get_json()["role"]), (200, "sys_admin"))

    def test_no_crea_un_segundo_administrador(self):
        self.crear()
        r = self.crear(usuario="otra_admin", correo="otra@ejemplo.mx")
        self.assertEqual(r.exit_code, 1)
        self.assertIn("Ya existe un administrador", r.output)
        self.assertEqual((len(self.cuentas.filas), self.operacion.revertidas), (1, 1))

    def test_no_reutiliza_el_correo_ni_el_usuario_de_un_cliente(self):
        self.app.test_client().post("/api/auth/register", json=datos())
        for cambios in [{"correo": "ana@ejemplo.mx"}, {"correo": "otra@ejemplo.mx", "usuario": "ana_ejemplo"}]:
            with self.subTest(**cambios):
                self.assertEqual(self.crear(**cambios).exit_code, 1)
                self.assertEqual(len(self.cuentas.filas), 1)

    def test_rechaza_datos_invalidos(self):
        for cambios in [{"contrasena": "once-letras"}, {"contrasena": "x" * 129}, {"contrasena": "mi-Ana_Admin-2026"},
                        {"usuario": "ana"}, {"usuario": "ana admin"}, {"correo": "sin-arroba"},
                        {"nacimiento": "17/05/1990"}, {"nacimiento": "2999-01-01"}, {"telefono": "123"}]:
            with self.subTest(**cambios):
                r = self.crear(**cambios)
                self.assertEqual(r.exit_code, 1)
                self.assertIn("Datos inválidos", r.output)
                self.assertEqual(self.cuentas.filas, [])

    def test_sin_confirmar_no_crea_nada(self):
        self.assertEqual(self.crear(confirmar="n").exit_code, 1)
        self.assertEqual(self.cuentas.filas, [])

    def test_si_falla_la_bitacora_se_revierte_sin_mostrar_datos(self):
        self.bitacora.error = IntegrityError("INSERT", {"password": "huella-secreta"}, Exception("detalle"))
        r = self.crear()
        self.assertEqual((r.exit_code, self.operacion.confirmadas, self.operacion.revertidas), (1, 0, 1))
        self.assertNotIn("huella-secreta", r.output)


if __name__ == "__main__":
    unittest.main()
