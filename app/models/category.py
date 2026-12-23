from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Category(db.Model):
    """Categorias de pontos turísticos e eventos (V1)."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(120), nullable=False, unique=True, index=True)
    description = db.Column(db.Text, default="")
    icon = db.Column(db.String(60), default="bi-geo-alt")
    created_at = db.Column(db.DateTime, default=utcnow)

    places = db.relationship("Place", back_populates="category", lazy="dynamic")
    events = db.relationship("Event", back_populates="category", lazy="dynamic")
    preferences = db.relationship(
        "UserPreference", back_populates="category", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Category {self.name}>"
