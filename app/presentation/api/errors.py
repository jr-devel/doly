from flask import jsonify
from app.domain.exceptions import (
    ValidationError, ConflictError, AuthenticationError, NotFoundError, DomainError)

def register_error_handlers(app):
    @app.errorhandler(ValidationError)
    def _validation(e):
        return jsonify({"error": "validation_error", "messages": e.errors}), 422

    @app.errorhandler(ConflictError)
    def _conflict(e):
        return jsonify({"error": "conflict", "message": str(e)}), 409

    @app.errorhandler(AuthenticationError)
    def _auth(e):
        return jsonify({"error": "unauthorized", "message": str(e)}), 401

    @app.errorhandler(NotFoundError)
    def _notfound(e):
        return jsonify({"error": "not_found", "message": str(e)}), 404

    @app.errorhandler(DomainError)
    def _domain(e):
        return jsonify({"error": "domain_error", "message": str(e)}), 400
