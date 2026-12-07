import re

from werkzeug.security import check_password_hash, generate_password_hash

from database import db, utc_now

ROLE_USER = 'user'
ROLE_ADMIN = 'admin'
ROLE_MANAGER = 'manager'
VALID_ROLES = (ROLE_USER, ROLE_ADMIN, ROLE_MANAGER)
DEFAULT_ROLE = ROLE_USER
MIN_PASSWORD_LENGTH = 4
EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')

# Campos públicos: o hash da senha nunca sai na resposta.
PUBLIC_FIELDS = ('id', 'name', 'email', 'role', 'active')


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=DEFAULT_ROLE)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        data = {field: getattr(self, field) for field in PUBLIC_FIELDS}
        data['created_at'] = str(self.created_at)
        return data

    def set_password(self, plain_password):
        self.password = generate_password_hash(plain_password)

    def check_password(self, plain_password):
        return check_password_hash(self.password, plain_password)

    def is_admin(self):
        return self.role == ROLE_ADMIN

    @staticmethod
    def is_valid_email(email):
        return bool(EMAIL_PATTERN.match(email))

    @staticmethod
    def is_valid_role(role):
        return role in VALID_ROLES

    # --- acesso a dados ---

    @staticmethod
    def get(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def get_by_email(email):
        return User.query.filter_by(email=email).first()

    @staticmethod
    def list_all():
        return User.query.order_by(User.id).all()

    @staticmethod
    def count():
        return User.query.count()
