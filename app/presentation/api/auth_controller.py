from flask import Blueprint, request, jsonify, g
from dataclasses import asdict
from app.application.use_cases.register_user import RegisterUserUseCase
from app.application.use_cases.authenticate_user import AuthenticateUserUseCase
from app.application.dto.auth_dto import RegisterRequest, AuthRequest
from app.presentation.api.security import token_required
import app.infrastructure.logging.log_control as log


def create_auth_blueprint(register_uc: RegisterUserUseCase,
                          authenticate_uc: AuthenticateUserUseCase) -> Blueprint:
    """Fábrica de blueprint: el factory de la app le pasa los casos de uso ya
    cableados con sus adaptadores (composition root)."""
    bp = Blueprint("auth_api", __name__, url_prefix="/api/auth")

    @bp.post("/register")
    def register():
        data = request.get_json(silent=True) or {}
        req = RegisterRequest(
            full_name=data.get("full_name", "").strip(),
            birth_date=data.get("birth_date", "").strip(),
            email=data.get("email", "").strip(),
            phone=data.get("phone", "").strip(),
            username=data.get("username", "").strip(),
            password=data.get("password", ""),
            role=data.get("role", "").strip(),
        )
        result = register_uc.execute(req)   # los errores los captura errors.py
        log.log_info(f"Usuario registrado: {result.username}")
        return jsonify(asdict(result)), 201

    @bp.post("/login")
    def login():
        data = request.get_json(silent=True) or {}
        req = AuthRequest(username=data.get("username", "").strip(),
                          password=data.get("password", ""))
        result = authenticate_uc.execute(req)
        log.log_info(f"Login OK: {result.username}")
        return jsonify(asdict(result)), 200

    @bp.get("/me")
    @token_required
    def me():
        """Endpoint protegido de ejemplo: devuelve el payload del token."""
        return jsonify({"id_user": int(g.user["sub"]), "role": g.user.get("role")}), 200

    return bp
