from app.extensions import db
from app.models.category import utcnow


class Favorite(db.Model):
    """Relacionamento N:N entre usuários e pontos turísticos favoritados (V2)."""

    __tablename__ = "favorites"
    __table_args__ = (
        db.UniqueConstraint("user_id", "place_id", name="uq_user_place_favorite"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    user = db.relationship("User", back_populates="favorites")
    place = db.relationship("Place", back_populates="favorites")
