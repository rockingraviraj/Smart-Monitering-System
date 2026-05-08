import numpy as np
import pandas as pd


def build_task_analytics(tasks):
    rows = [
        {
            "status": task.status,
            "priority": task.priority,
            "created_date": task.created_at,
        }
        for task in tasks
    ]
    df = pd.DataFrame(rows, columns=["status", "priority", "created_date"])

    total = int(len(df))
    completed = int((df["status"] == "completed").sum()) if total else 0
    pending = int((df["status"] != "completed").sum()) if total else 0
    completion_percentage = float(np.round((completed / total) * 100, 2)) if total else 0.0

    status_counts = (
        df["status"].value_counts().reindex(["pending", "in_progress", "completed"], fill_value=0).astype(int).to_dict()
        if total
        else {"pending": 0, "in_progress": 0, "completed": 0}
    )
    priority_counts = (
        df["priority"].value_counts().reindex(["low", "medium", "high", "urgent"], fill_value=0).astype(int).to_dict()
        if total
        else {"low": 0, "medium": 0, "high": 0, "urgent": 0}
    )

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "completion_percentage": completion_percentage,
        "status_counts": status_counts,
        "priority_counts": priority_counts,
    }
