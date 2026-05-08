from flask import Blueprint, session

from ..models import Task
from ..services import build_task_analytics
from ..utils import api_success, login_required_json

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.get("")
@login_required_json
def analytics():
    tasks = Task.query.filter_by(user_id=session["user_id"]).all()
    return api_success({"analytics": build_task_analytics(tasks)})
