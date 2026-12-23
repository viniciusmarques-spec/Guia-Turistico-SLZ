from app.extensions import db
from app.models.category import utcnow


class Review(db.Model):
    """Avaliações de pontos turísticos (V2 + status de moderação V4)."""

    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False, index=True)
    rating = db.Column(db.Integer, nullable=False)  # 1..5
    comment = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(20), nullable=False, default="approved")  # approved | pending | rejected
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    user = db.relationship("User", back_populates="reviews")
    place = db.relationship("Place", back_populates="reviews")
    reports = db.relationship("Report", back_populates="review", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Review {self.rating}* place={self.place_id} user={self.user_id}>"


class PartnerReview(db.Model):
    """Avaliações de serviços/passeios de parceiros com resposta do parceiro (V5)."""

    __tablename__ = "partner_reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    service_id = db.Column(db.Integer, db.ForeignKey("services.id"), nullable=False, index=True)
    rating = db.Column(db.Integer, nullable=False)  # 1..5
    comment = db.Column(db.Text, nullable=False, default="")
    partner_reply = db.Column(db.Text, default="")
    replied_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    user = db.relationship("User", back_populates="partner_reviews")
    service = db.relationship("Service", back_populates="reviews")
