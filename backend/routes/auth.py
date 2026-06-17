from flask import Blueprint, jsonify, request

from ..services.auth_service import login_user, register_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    user, error = register_user(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 400
    return jsonify({"message": "User registered successfully", "user": user.to_dict()}), 201


@auth_bp.post("/login")
def login():
    payload, error = login_user(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 401
    return jsonify(payload)

