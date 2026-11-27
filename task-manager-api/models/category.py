from database import PersistenceMixin, db, utc_now

DEFAULT_COLOR = "#000000"
COLOR_LENGTH = 7
COLOR_PREFIX = "#"


def is_valid_color(color):
    return isinstance(color, str) and len(color) == COLOR_LENGTH and color.startswith(COLOR_PREFIX)


class Category(PersistenceMixin, db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    color = db.Column(db.String(7), default=DEFAULT_COLOR)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "color": self.color,
            "created_at": str(self.created_at),
        }
