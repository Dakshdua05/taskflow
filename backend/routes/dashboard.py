from datetime import date

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from ..models import Task
from ..utils.security import current_user_id

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("")
@jwt_required()
def dashboard():
    user_id = current_user_id()
    total = Task.query.filter_by(user_id=user_id).count()
    completed = Task.query.filter_by(user_id=user_id, status="Completed").count()
    pending = Task.query.filter(Task.user_id == user_id, Task.status != "Completed").count()
    high_priority = Task.query.filter_by(user_id=user_id, priority="High").count()
    due_today = Task.query.filter_by(user_id=user_id, due_date=date.today()).count()
    completion_rate = round((completed / total) * 100, 2) if total else 0
    return jsonify(
        {
            "total_tasks": total,
            "completed_tasks": completed,
            "pending_tasks": pending,
            "completion_rate": completion_rate,
            "high_priority_tasks": high_priority,
            "tasks_due_today": due_today,
        }
    )
