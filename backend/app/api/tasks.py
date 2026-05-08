from flask import Blueprint, request, session

from ..extensions import db, socketio
from ..models import Task
from ..utils import api_error, api_success, login_required_json

tasks_bp = Blueprint("tasks", __name__)


def _query_for_current_user():
    return Task.query.filter_by(user_id=session["user_id"])


def _validate_task_payload(payload, partial=False):
    errors = {}
    title = payload.get("title")
    description = payload.get("description")
    priority = payload.get("priority")
    status = payload.get("status")

    if not partial or title is not None:
        if not str(title or "").strip():
            errors["title"] = "Title is required."
        elif len(str(title).strip()) > 180:
            errors["title"] = "Title must be 180 characters or fewer."

    if not partial or description is not None:
        if description is None:
            errors["description"] = "Description is required."

    if priority is not None and priority not in Task.VALID_PRIORITIES:
        errors["priority"] = f"Priority must be one of {sorted(Task.VALID_PRIORITIES)}."

    if status is not None and status not in Task.VALID_STATUSES:
        errors["status"] = f"Status must be one of {sorted(Task.VALID_STATUSES)}."

    return errors


def _broadcast_task_event(action, task=None, task_id=None):
    socketio.emit(
        "task_update",
        {
            "action": action,
            "task": task.to_dict() if task else None,
            "task_id": task_id or (task.id if task else None),
        },
        room=f"user:{session['user_id']}",
    )


@tasks_bp.get("")
@login_required_json
def get_tasks():
    status = request.args.get("status")
    priority = request.args.get("priority")
    search = (request.args.get("search") or "").strip()
    sort = request.args.get("sort", "newest")

    query = _query_for_current_user()
    if status in Task.VALID_STATUSES:
        query = query.filter_by(status=status)
    if priority in Task.VALID_PRIORITIES:
        query = query.filter_by(priority=priority)
    if search:
        pattern = f"%{search}%"
        query = query.filter(Task.title.ilike(pattern) | Task.description.ilike(pattern))

    if sort == "oldest":
        query = query.order_by(Task.created_at.asc())
    elif sort == "priority":
        order = db.case(
            (Task.priority == "urgent", 0),
            (Task.priority == "high", 1),
            (Task.priority == "medium", 2),
            (Task.priority == "low", 3),
            else_=4,
        )
        query = query.order_by(order, Task.created_at.desc())
    else:
        query = query.order_by(Task.created_at.desc())

    return api_success({"tasks": [task.to_dict() for task in query.all()]})


@tasks_bp.post("")
@login_required_json
def add_task():
    payload = request.get_json(silent=True) or {}
    errors = _validate_task_payload(payload)
    if errors:
        return api_error("Task validation failed.", 422, errors)

    task = Task(
        user_id=session["user_id"],
        title=payload["title"].strip(),
        description=(payload.get("description") or "").strip(),
        priority=payload.get("priority", "medium"),
        status=payload.get("status", "pending"),
    )
    db.session.add(task)
    db.session.commit()
    _broadcast_task_event("created", task)
    return api_success({"task": task.to_dict()}, "Task added successfully.", 201)


@tasks_bp.put("/<int:task_id>")
@login_required_json
def update_task(task_id):
    task = _query_for_current_user().filter_by(id=task_id).first()
    if not task:
        return api_error("Task not found.", 404)

    payload = request.get_json(silent=True) or {}
    errors = _validate_task_payload(payload, partial=True)
    if errors:
        return api_error("Task validation failed.", 422, errors)

    if "title" in payload:
        task.title = payload["title"].strip()
    if "description" in payload:
        task.description = (payload.get("description") or "").strip()
    if "priority" in payload:
        task.priority = payload["priority"]
    if "status" in payload:
        task.status = payload["status"]

    db.session.commit()
    _broadcast_task_event("updated", task)
    return api_success({"task": task.to_dict()}, "Task updated successfully.")


@tasks_bp.delete("/<int:task_id>")
@login_required_json
def delete_task(task_id):
    task = _query_for_current_user().filter_by(id=task_id).first()
    if not task:
        return api_error("Task not found.", 404)

    db.session.delete(task)
    db.session.commit()
    _broadcast_task_event("deleted", task_id=task_id)
    return api_success({"task_id": task_id}, "Task deleted successfully.")
