from datetime import timedelta

from controllers.task_controller import completion_rate
from database import utc_now
from errors.handlers import NotFoundError
from models.category import Category
from models.task import (
    HIGH_PRIORITY_MAX,
    STATUS_CANCELLED,
    STATUS_DONE,
    STATUS_IN_PROGRESS,
    STATUS_PENDING,
    Task,
)
from models.user import User

RECENT_ACTIVITY_DAYS = 7
PRIORITY_LABELS = {1: 'critical', 2: 'high', 3: 'medium', 4: 'low', 5: 'minimal'}


def summary_report():
    now = utc_now()
    by_status = Task.counts_by_status()
    by_priority = Task.counts_by_priority()

    overdue_tasks = [
        {
            'id': task.id,
            'title': task.title,
            'due_date': str(task.due_date),
            'days_overdue': (now - task.due_date).days,
        }
        for task in Task.list_all()
        if task.is_overdue(now)
    ]

    since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    totals_by_user = Task.counts_by_user()
    done_by_user = Task.done_counts_by_user()
    user_productivity = []
    for user in User.list_all():
        total = totals_by_user.get(user.id, 0)
        completed = done_by_user.get(user.id, 0)
        user_productivity.append({
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': completion_rate(completed, total),
        })

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': Task.count(),
            'total_users': User.count(),
            'total_categories': Category.count(),
        },
        'tasks_by_status': {
            'pending': by_status.get(STATUS_PENDING, 0),
            'in_progress': by_status.get(STATUS_IN_PROGRESS, 0),
            'done': by_status.get(STATUS_DONE, 0),
            'cancelled': by_status.get(STATUS_CANCELLED, 0),
        },
        'tasks_by_priority': {
            label: by_priority.get(priority, 0) for priority, label in PRIORITY_LABELS.items()
        },
        'overdue': {
            'count': len(overdue_tasks),
            'tasks': overdue_tasks,
        },
        'recent_activity': {
            'tasks_created_last_7_days': Task.count_created_since(since),
            'tasks_completed_last_7_days': Task.count_done_since(since),
        },
        'user_productivity': user_productivity,
    }


def user_report(user_id):
    user = User.get(user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')

    tasks = Task.list_by_user(user_id)
    now = utc_now()
    by_status = {status: 0 for status in (STATUS_DONE, STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_CANCELLED)}
    for task in tasks:
        if task.status in by_status:
            by_status[task.status] += 1
    done = by_status[STATUS_DONE]

    return {
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
        },
        'statistics': {
            'total_tasks': len(tasks),
            'done': done,
            'pending': by_status[STATUS_PENDING],
            'in_progress': by_status[STATUS_IN_PROGRESS],
            'cancelled': by_status[STATUS_CANCELLED],
            'overdue': sum(1 for task in tasks if task.is_overdue(now)),
            'high_priority': sum(1 for task in tasks if task.priority <= HIGH_PRIORITY_MAX),
            'completion_rate': completion_rate(done, len(tasks)),
        },
    }
