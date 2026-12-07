from sqlalchemy import func
from sqlalchemy.orm import joinedload

from database import db, utc_now

STATUS_PENDING = 'pending'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_DONE = 'done'
STATUS_CANCELLED = 'cancelled'
VALID_STATUSES = (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
CLOSED_STATUSES = (STATUS_DONE, STATUS_CANCELLED)

MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200
MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3
HIGH_PRIORITY_MAX = 2  # prioridades 1 e 2 contam como "alta"
DUE_DATE_FORMAT = '%Y-%m-%d'


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else [],
        }

    def set_tags(self, tags):
        self.tags = ','.join(tags) if isinstance(tags, list) else tags

    @staticmethod
    def is_valid_status(status):
        return status in VALID_STATUSES

    @staticmethod
    def is_valid_priority(priority):
        return MIN_PRIORITY <= priority <= MAX_PRIORITY

    def is_overdue(self, now=None):
        if not self.due_date or self.status in CLOSED_STATUSES:
            return False
        return self.due_date < (now or utc_now())

    # --- acesso a dados ---

    @staticmethod
    def get(task_id):
        return db.session.get(Task, task_id)

    @staticmethod
    def list_all():
        return Task.query.order_by(Task.id).all()

    @staticmethod
    def list_with_relations():
        return (Task.query
                .options(joinedload(Task.user), joinedload(Task.category))
                .order_by(Task.id).all())

    @staticmethod
    def list_by_user(user_id):
        return Task.query.filter_by(user_id=user_id).order_by(Task.id).all()

    @staticmethod
    def search(text=None, status=None, priority=None, user_id=None):
        query = Task.query
        if text:
            pattern = f'%{text}%'
            query = query.filter(db.or_(Task.title.like(pattern), Task.description.like(pattern)))
        if status:
            query = query.filter(Task.status == status)
        if priority is not None:
            query = query.filter(Task.priority == priority)
        if user_id is not None:
            query = query.filter(Task.user_id == user_id)
        return query.order_by(Task.id).all()

    @staticmethod
    def count():
        return Task.query.count()

    @staticmethod
    def _grouped_counts(column, *filters):
        rows = db.session.query(column, func.count(Task.id)).filter(*filters).group_by(column).all()
        return dict(rows)

    @staticmethod
    def counts_by_status():
        return Task._grouped_counts(Task.status)

    @staticmethod
    def counts_by_priority():
        return Task._grouped_counts(Task.priority)

    @staticmethod
    def counts_by_user():
        return Task._grouped_counts(Task.user_id)

    @staticmethod
    def done_counts_by_user():
        return Task._grouped_counts(Task.user_id, Task.status == STATUS_DONE)

    @staticmethod
    def counts_by_category():
        return Task._grouped_counts(Task.category_id)

    @staticmethod
    def count_created_since(moment):
        return Task.query.filter(Task.created_at >= moment).count()

    @staticmethod
    def count_done_since(moment):
        return Task.query.filter(Task.status == STATUS_DONE, Task.updated_at >= moment).count()

    @staticmethod
    def detach_category(category_id):
        Task.query.filter_by(category_id=category_id).update({'category_id': None})
