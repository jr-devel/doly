import os
from flask import Flask
from sqlalchemy import create_engine, text
from flask_sqlalchemy import SQLAlchemy
import app.infrastructure.logging.log_control as log

# Instancia única de SQLAlchemy. Es el "motor" de persistencia que comparten
# todos los modelos ORM y los repositorios (adaptadores) del lado de infraestructura.
db = SQLAlchemy()

def init_db(app: Flask) -> None:
    """Vincula SQLAlchemy con la app Flask. Se llama una sola vez en el factory."""
    app.config['SQLALCHEMY_DATABASE_URI'] = app.config.get('DATABASE_URL') or os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

def test_conn() -> bool:
    """Prueba de conectividad independiente (útil en CI / arranque)."""
    try:
        engine = create_engine(os.getenv('DATABASE_URL'))
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version()")).scalar()
            log.log_info(f"Database version: {version}")
        return True
    except Exception as e:
        log.log_error(f"Database connection failed: {e}")
        return False