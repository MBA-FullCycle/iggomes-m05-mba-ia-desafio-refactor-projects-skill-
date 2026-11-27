"""Relatórios agregados de tasks e produtividade."""
from datetime import timedelta

from controllers.task_controller import count_tasks_by_status
from database import utc_now
from errors.handlers import NotFoundError
from models.category import Category
from models.task import MAX_PRIORITY, MIN_PRIORITY, STATUS_DONE, TASK_STATUSES, Task, completion_rate
from models.user import User

RECENT_ACTIVITY_DAYS = 7
HIGH_PRIORITY_MAX = 2  # prioridades 1 e 2 contam como alta prioridade
PRIORITY_LABELS = {1: "critical", 2: "high", 3: "medium", 4: "low", 5: "minimal"}


def _overdue_entry(task, now):
    return {
        "id": task.id,
        "title": task.title,
        "due_date": str(task.due_date),
        "days_overdue": task.days_overdue(now),
    }


def _user_productivity():
    totals = Task.count_by_user()
    completed = Task.count_by_user(status=STATUS_DONE)
    stats = []
    for user in User.list_all():
        total = totals.get(user.id, 0)
        done = completed.get(user.id, 0)
        stats.append({
            "user_id": user.id,
            "user_name": user.name,
            "total_tasks": total,
            "completed_tasks": done,
            "completion_rate": completion_rate(done, total),
        })
    return stats


def summary_report():
    now = utc_now()
    since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    by_priority = Task.count_by_priority()
    overdue = [_overdue_entry(task, now) for task in Task.list_all() if task.is_overdue(now)]

    return {
        "generated_at": str(now),
        "overview": {
            "total_tasks": Task.count_all(),
            "total_users": User.count_all(),
            "total_categories": Category.count_all(),
        },
        "tasks_by_status": count_tasks_by_status(),
        "tasks_by_priority": {
            PRIORITY_LABELS[priority]: by_priority.get(priority, 0)
            for priority in range(MIN_PRIORITY, MAX_PRIORITY + 1)
        },
        "overdue": {
            "count": len(overdue),
            "tasks": overdue,
        },
        "recent_activity": {
            "tasks_created_last_7_days": Task.count_created_since(since),
            "tasks_completed_last_7_days": Task.count_done_updated_since(since),
        },
        "user_productivity": _user_productivity(),
    }


def user_report(user_id):
    user = User.get_by_id(user_id)
    if user is None:
        raise NotFoundError("Usuário não encontrado")

    tasks = Task.list_by_user(user_id)
    now = utc_now()
    by_status = {status: 0 for status in TASK_STATUSES}
    for task in tasks:
        if task.status in by_status:
            by_status[task.status] += 1
    total = len(tasks)

    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
        },
        "statistics": {
            "total_tasks": total,
            **by_status,
            "overdue": sum(1 for task in tasks if task.is_overdue(now)),
            "high_priority": sum(1 for task in tasks if task.priority <= HIGH_PRIORITY_MAX),
            "completion_rate": completion_rate(by_status[STATUS_DONE], total),
        },
    }
