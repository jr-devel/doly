import os
from flask import Flask
from flask_migrate import Migrate
from dotenv import load_dotenv

from app.config import get_config, get_secret_key
from app.infrastructure.persistence.database import db, init_db
import app.infrastructure.persistence.orm  # registra todos los modelos en SQLAlchemy

# Adaptadores (infraestructura)
from app.infrastructure.security.werkzeug_password_hasher import WerkzeugPasswordHasher
from app.infrastructure.security.jwt_token_provider import JwtTokenProvider
from app.infrastructure.persistence.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.infrastructure.persistence.repositories.sqlalchemy_persona_repository import SqlAlchemyPersonaRepository
from app.infrastructure.persistence.repositories.sqlalchemy_user_account_repository import SqlAlchemyUserAccountRepository
from app.infrastructure.persistence.repositories.sqlalchemy_client_repository import SqlAlchemyClientRepository
from app.infrastructure.persistence.repositories.sqlalchemy_audit_log_repository import SqlAlchemyAuditLogRepository

# Casos de uso (aplicación)
from app.application.use_cases.register_user import RegisterUserUseCase
from app.application.use_cases.authenticate_user import AuthenticateUserUseCase
from app.application.use_cases.create_first_admin import CreateFirstAdminUseCase

# Presentación
from app.presentation.api.auth_controller import create_auth_blueprint
from app.presentation.api.errors import register_error_handlers
from app.presentation.cli.admin_commands import create_first_admin_command


def create_app(config_name: str | None = None) -> Flask:
    load_dotenv()
    app = Flask(__name__)
    secret_key = get_secret_key()
    app.config.from_object(get_config(config_name))
    app.config["SECRET_KEY"] = secret_key

    init_db(app)

    # ---- Flask-Migrate: expone los comandos `flask db ...` (Alembic) ----
    # Necesita `db` ya vinculado (init_db) y que los modelos ORM estén
    # importados arriba, para que el autogenerate "vea" todas las tablas.
    Migrate(app, db)

    # ---- CORS para el front React (Vite en :5173 por defecto) ----
    try:
        from flask_cors import CORS
        CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    except ImportError:
        pass  # instala flask-cors para habilitarlo

    # ---- Composition root: se ELIGEN los adaptadores concretos aquí ----
    hasher = WerkzeugPasswordHasher()
    token_provider = JwtTokenProvider(secret=app.config["SECRET_KEY"],
                                      expires_minutes=app.config["JWT_EXPIRES_MINUTES"])
    app.token_provider = token_provider  # usado por @token_required

    personas = SqlAlchemyPersonaRepository()
    users = SqlAlchemyUserAccountRepository()
    clients = SqlAlchemyClientRepository()
    uow = SqlAlchemyUnitOfWork()

    register_uc = RegisterUserUseCase(personas, users, clients, hasher, uow)
    authenticate_uc = AuthenticateUserUseCase(users, hasher, token_provider)

    # ---- Blueprints (API) ----
    app.register_blueprint(create_auth_blueprint(register_uc, authenticate_uc))
    register_error_handlers(app)

    # ---- Comandos del servidor ----
    first_admin_uc = CreateFirstAdminUseCase(personas, users, SqlAlchemyAuditLogRepository(), hasher, uow)
    app.cli.add_command(create_first_admin_command(first_admin_uc))

    @app.get("/api/health")
    def health():
        return {"status": "ok"}, 200

    return app