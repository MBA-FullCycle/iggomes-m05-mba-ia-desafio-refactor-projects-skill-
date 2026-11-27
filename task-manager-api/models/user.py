import re

from werkzeug.security import check_password_hash, generate_password_hash

from database import PersistenceMixin, db, utc_now

USER_ROLES = ("user", "admin", "manager")
DEFAULT_ROLE = "user"
MIN_PASSWORD_LENGTH = 4
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$")

# Campos expostos pela API. O hash da senha nunca sai do model.
PUBLIC_FIELDS = ("id", "name", "email", "role", "active")


def is_valid_email(email):
    return isinstance(email, str) and EMAIL_PATTERN.match(email) is not None


class User(PersistenceMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=DEFAULT_ROLE)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        data = {field: getattr(self, field) for field in PUBLIC_FIELDS}
        data["created_at"] = str(self.created_at)
        return data

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalars(db.select(cls).filter_by(email=email)).first()
