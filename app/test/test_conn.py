import os
import psycopg2 as db

def load_dotenv_file():
    load_dotenv = False
    try:
        from dotenv import load_dotenv as ld
        ld()
        load_dotenv = True
    except Exception as e:
        print(f"No se pudo cargar el archivo .env\nException: {e}")
    return load_dotenv

# El nombre no empieza con "test" para que pytest no la ejecute: se conecta a la base real.
# Se usa solo a mano: python app/test/test_conn.py
def check_conn():
    if load_dotenv_file():
        # SQLAlchemy admite "postgresql+psycopg2://"; psycopg2 solo entiende "postgresql://".
        dsn = os.getenv('DATABASE_URL', '').replace('postgresql+psycopg2://', 'postgresql://', 1)
        try:
            with db.connect(dsn) as conn:
                with conn.cursor() as c:
                    c.execute('SELECT VERSION();')
                    version = c.fetchone()
                    print(f"PostgreSQL version: {version[0]}")
                    return True
            print("✅ Conectado correctamente a la base de datos Neon.tech")
        except Exception as e:
            # El mensaje original puede incluir la dirección de la base con su contraseña.
            print(f"❌ Error al conectar con Neon.tech: {type(e).__name__}. Revisa DATABASE_URL y la red.")
            return False

if __name__ == '__main__':
    print(f"Conexion exitosa: {check_conn()}")