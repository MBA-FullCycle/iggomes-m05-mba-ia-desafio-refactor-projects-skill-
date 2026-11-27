from sqlalchemy.orm import selectinload

from database import PersistenceMixin, db, utc_now

TASK_STATUSES = ("pending", "in_progress", "done", "cancelled")
CLOSED_STATUSES = ("done", "cancelled")
STATUS_DONE = "done"
DEFAULT_STATUS = "pending"

MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3

MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200

DUE_DATE_FORMAT = "%Y-%m-%d"
TAG_SEPARATOR = ","


def completion_rate(done, total):
    """Percentual de tasks concluídas com duas casas; 0 quando não há tasks."""
    return round((done / total) * 100, 2) if total > 0 else 0


def join_tags(tags):
    """Lista de tags vira texto separado por vírgula; outros valores são mantidos."""
    return TAG_SEPARATOR.join(tags) if isinstance(tags, list) else tags


class Task(PersistenceMixin, db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=DEFAULT_STATUS)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship("User", backref="tasks")
    category = db.relationship("Category", backref="tasks")

    # --- serialização -------------------------------------------------------

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "created_at": str(self.created_at),
            "updated_at": str(self.updated_at),
            "due_date": str(self.due_date) if self.due_date else None,
            "tags": self.tags.split(TAG_SEPARATOR) if self.tags else [],
        }

    def to_summary_dict(self, now=None):
        """Formato resumido usado na listagem de tasks de um usuário."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "created_at": str(self.created_at),
            "due_date": str(self.due_date) if self.due_date else None,
            "overdue": self.is_overdue(now),
        }

    # --- regras da entidade -------------------------------------------------

    @staticmethod
    def is_valid_status(status):
        return status in TASK_STATUSES

    @staticmethod
    def is_valid_priority(priority):
        return MIN_PRIORITY <= priority <= MAX_PRIORITY

    def is_overdue(self, now=None):
        """Atrasada: tem prazo vencido e não está concluída nem cancelada."""
        if not self.due_date or self.status in CLOSED_STATUSES:
            return False
        return self.due_date < (now or utc_now())

    def days_overdue(self, now=None):
        return ((now or utc_now()) - self.due_date).days

    # --- consultas ----------------------------------------------------------

    @classmethod
    def list_with_relations(cls):
        query = (
            db.select(cls)
            .options(selectinload(cls.user), selectinload(cls.category))
            .order_by(cls.id)
        )
        return db.session.scalars(query).all()

    @classmethod
    def list_by_user(cls, user_id):
        return db.session.scalars(db.select(cls).filter_by(user_id=user_id).order_by(cls.id)).all()

    @classmethod
    def search(cls, text=None, status=None, priority=None, user_id=None):
        query = db.select(cls)
        if text:
            query = query.where(db.or_(cls.title.like(f"%{text}%"), cls.description.like(f"%{text}%")))
        if status:
            query = query.where(cls.status == status)
        if priority is not None:
            query = query.where(cls.priority == priority)
        if user_id is not None:
            query = query.where(cls.user_id == user_id)
        return db.session.scalars(query.order_by(cls.id)).all()

    @classmethod
    def _count_grouped_by(cls, column, *conditions):
        query = db.select(column, db.func.count(cls.id))
        if conditions:
            query = query.where(*conditions)
        return dict(db.session.execute(query.group_by(column)).all())

    @classmethod
    def count_by_status(cls):
        return cls._count_grouped_by(cls.status)

    @classmethod
    def count_by_priority(cls):
        return cls._count_grouped_by(cls.priority)

    @classmethod
    def count_by_user(cls, status=None):
        conditions = [cls.status == status] if status else []
        return cls._count_grouped_by(cls.user_id, *conditions)

    @classmethod
    def count_by_category(cls):
        return cls._count_grouped_by(cls.category_id)

    @classmethod
    def count_created_since(cls, since):
        return db.session.scalar(db.select(db.func.count(cls.id)).where(cls.created_at >= since))

    @classmethod
    def count_done_updated_since(cls, since):
        query = db.select(db.func.count(cls.id)).where(cls.status == STATUS_DONE, cls.updated_at >= since)
        return db.session.scalar(query)
