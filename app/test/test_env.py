import os

load_dotenv = False
try:
    from dotenv import load_dotenv as ld
    ld()
    load_dotenv = True
except ImportError:
    print("No se pudo cargar el archivo .env")

if __name__ == '__main__':
    if load_dotenv:
        print(f"FLASK_ENV: {os.getenv('FLASK_ENV')}")
        # De las claves solo se indica si existen. Nunca se muestra su valor (RT-014).
        for name in ('SECRET_KEY', 'DATABASE_URL'):
            print(f"{name}: {'definida' if os.getenv(name) else 'falta'}")
