from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Task
from ..services.task_service import apply_task_payload, build_task, query_tasks, search_tasks
from ..utils.security import current_user_id

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.get("")
@jwt_required()
def list_tasks():
    query, error = query_tasks(current_user_id(), request.args)
    if error:
        return jsonify({"error": error}), 400
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 50)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify(
        {
            "items": [task.to_dict() for task in pagination.items],
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        }
    )


@tasks_bp.post("")
@jwt_required()
def create_task():
    task, error = build_task(request.get_json(silent=True) or {}, current_user_id())
    if error:
        return jsonify({"error": error}), 400
    return jsonify(task.to_dict()), 201


@tasks_bp.get("/search")
@jwt_required()
def search():
    term = request.args.get("q", "").strip()
    if not term:
        return jsonify({"error": "Search query q is required"}), 400
    return jsonify([task.to_dict() for task in search_tasks(current_user_id(), term)])


@tasks_bp.put("/<int:task_id>")
@jwt_required()
def update_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user_id()).first_or_404()
    error = apply_task_payload(task, request.get_json(silent=True) or {}, current_user_id())
    if error:
        return jsonify({"error": error}), 400
    db.session.commit()
    return jsonify(task.to_dict())


@tasks_bp.delete("/<int:task_id>")
@jwt_required()
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user_id()).first_or_404()
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted successfully"})

