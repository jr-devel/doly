from functools import wraps
from flask import request, g, current_app, jsonify

def token_required(fn):
    """Valida 'Authorization: Bearer <jwt>' y expone el payload en flask.g.user."""
    @wraps(fn) # para preservar el nombre y docstring de la función original, útil para debugging y documentación
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": "unauthorized", "message": "Falta el token."}), 401
        token = auth.split(" ", 1)[1].strip()
        try:
            g.user = current_app.token_provider.decode(token)
        except Exception:
            return jsonify({"error": "unauthorized", "message": "Token inválido o expirado."}), 401
        return fn(*args, **kwargs)
    return wrapper

def roles_required(*roles):
    """Restringe por rol. Usar después de token_required."""
    def deco(fn):
        @wraps(fn) # para preservar el nombre y docstring de la función original, útil para debugging y documentación
        def wrapper(*args, **kwargs):
            if g.get("user", {}).get("role") not in roles:
                return jsonify({"error": "forbidden", "message": "Permiso insuficiente."}), 403
            return fn(*args, **kwargs)
        return wrapper
    return deco
