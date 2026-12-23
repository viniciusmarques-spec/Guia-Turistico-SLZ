from app.extensions import db
from app.models.category import utcnow


class Notification(db.Model):
    """Notificações para usuários (V4)."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    link = db.Column(db.String(255), default="")
    read = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    user = db.relationship("User", back_populates="notifications")


class Report(db.Model):
    """Denúncias de avaliações ou informações incorretas (V4)."""

    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    review_id = db.Column(db.Integer, db.ForeignKey("reviews.id"), nullable=True, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=True, index=True)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="open")  # open | resolved | dismissed
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    user = db.relationship("User", back_populates="reports")
    review = db.relationship("Review", back_populates="reports")
    place = db.relationship("Place")


class PlaceView(db.Model):
    """Histórico de visualizações de locais para recomendações e analytics (V4)."""

    __tablename__ = "place_views"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False, index=True)
    viewed_at = db.Column(db.DateTime, default=utcnow, index=True)

    place = db.relationship("Place", back_populates="views")
