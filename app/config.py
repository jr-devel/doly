import os
from datetime import timedelta

# Valor que estuvo escrito aquí y es público en Git. Solo se conserva para rechazarlo.
_CLAVE_PUBLICADA = "dev-only-change-me"

def get_secret_key() -> str:
    """Devuelve SECRET_KEY o impide el inicio. Sin una clave propia, cualquiera
    podría firmar un token de administrador (RS-022).
    Debe llamarse después de load_dotenv(), para que también lea el archivo .env."""
    key = os.getenv("SECRET_KEY", "")
    if not key.strip() or key == _CLAVE_PUBLICADA:
        raise RuntimeError(
            "Falta SECRET_KEY o tiene el valor de ejemplo. Define una clave propia en el entorno. "
            'Puedes generarla con: python -c "import secrets; print(secrets.token_urlsafe(48))"')
    return key

class Config:
    # SECRET_KEY no tiene valor por defecto: create_app la obtiene con get_secret_key().
    DATABASE_URL = os.getenv("DATABASE_URL")
    JWT_EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", "60"))
    # Orígenes permitidos para el front React (separados por coma)
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

class DevConfig(Config):
    DEBUG = True

class ProdConfig(Config):
    DEBUG = False

class TestConfig(Config):
    TESTING = True
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///:memory:")

_MAP = {"development": DevConfig, "production": ProdConfig, "testing": TestConfig}

def get_config(name: str | None = None) -> type[Config]:
    """Devuelve la configuración del entorno o impide el inicio (RS-024).
    No elige una por defecto: suponer «development» dejaría activa la depuración en producción."""
    env = (name or os.getenv("FLASK_ENV", "")).strip()
    if env not in _MAP:
        raise RuntimeError(f"Falta FLASK_ENV o no es válida. Usa una de estas: {', '.join(_MAP)}.")
    # Heroku define DYNO en todos sus procesos. Ahí solo se admite la configuración de producción.
    if os.getenv("DYNO") and env != "production":
        raise RuntimeError(f"FLASK_ENV vale «{env}» en Heroku. Debe ser «production».")
    return _MAP[env]
