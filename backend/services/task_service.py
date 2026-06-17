from sqlalchemy import or_

from ..extensions import db
from ..models import Project, Task
from ..utils.validators import normalize_priority, normalize_status, parse_due_date


def build_task(data, user_id):
    task = Task(user_id=user_id)
    error = apply_task_payload(task, data, user_id, partial=False)
    if error:
        return None, error
    db.session.add(task)
    db.session.commit()
    return task, None


def apply_task_payload(task, data, user_id, partial=True):
    if not partial and not data.get("title"):
        return "Title is required"

    if "title" in data:
        if not data["title"]:
            return "Title is required"
        task.title = data["title"].strip()
    if "description" in data:
        task.description = data.get("description") or ""

    if "priority" in data or not partial:
        priority, error = normalize_priority(data.get("priority"))
        if error:
            return error
        task.priority = priority

    if "status" in data or not partial:
        status, error = normalize_status(data.get("status"))
        if error:
            return error
        task.status = status

    if "due_date" in data:
        due_date, error = parse_due_date(data.get("due_date"))
        if error:
            return error
        task.due_date = due_date

    if "project_id" in data:
        project_id = data.get("project_id")
        if project_id in ("", None):
            task.project_id = None
        else:
            project = Project.query.filter_by(id=project_id, user_id=user_id).first()
            if not project:
                return "Project not found"
            task.project_id = project.id

    return None


def query_tasks(user_id, args):
    query = Task.query.filter_by(user_id=user_id)
    status, priority = args.get("status"), args.get("priority")
    if status:
        normalized, error = normalize_status(status)
        if error:
            return None, error
        query = query.filter_by(status=normalized)
    if priority:
        normalized, error = normalize_priority(priority)
        if error:
            return None, error
        query = query.filter_by(priority=normalized)
    if args.get("project_id"):
        query = query.filter_by(project_id=args.get("project_id"))
    return query.order_by(Task.created_at.desc()), None


def search_tasks(user_id, term):
    pattern = f"%{term}%"
    return (
        Task.query.filter_by(user_id=user_id)
        .filter(or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))
        .order_by(Task.created_at.desc())
        .all()
    )

