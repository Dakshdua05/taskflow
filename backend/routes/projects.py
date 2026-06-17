from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Project
from ..utils.security import current_user_id
from ..utils.validators import validate_required

projects_bp = Blueprint("projects", __name__)


@projects_bp.get("")
@jwt_required()
def list_projects():
    projects = (
        Project.query.filter_by(user_id=current_user_id())
        .order_by(Project.created_at.desc())
        .all()
    )
    return jsonify([project.to_dict() for project in projects])


@projects_bp.post("")
@jwt_required()
def create_project():
    data = request.get_json(silent=True) or {}
    error = validate_required(data, ["name"])
    if error:
        return jsonify({"error": error}), 400
    project = Project(
        name=data["name"].strip(),
        description=data.get("description") or "",
        user_id=current_user_id(),
    )
    db.session.add(project)
    db.session.commit()
    return jsonify(project.to_dict()), 201


@projects_bp.put("/<int:project_id>")
@jwt_required()
def update_project(project_id):
    project = Project.query.filter_by(id=project_id, user_id=current_user_id()).first_or_404()
    data = request.get_json(silent=True) or {}
    if "name" in data:
        if not data["name"]:
            return jsonify({"error": "Name is required"}), 400
        project.name = data["name"].strip()
    if "description" in data:
        project.description = data.get("description") or ""
    db.session.commit()
    return jsonify(project.to_dict())


@projects_bp.delete("/<int:project_id>")
@jwt_required()
def delete_project(project_id):
    project = Project.query.filter_by(id=project_id, user_id=current_user_id()).first_or_404()
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "Project deleted successfully"})

