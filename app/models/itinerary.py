from app.extensions import db
from app.models.category import utcnow


class Itinerary(db.Model):
    """Roteiros turísticos personalizados (V3)."""

    __tablename__ = "itineraries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, default="")
    start_date = db.Column(db.Date, nullable=True)
    is_public = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    user = db.relationship("User", back_populates="itineraries")
    items = db.relationship(
        "ItineraryPlace",
        back_populates="itinerary",
        cascade="all, delete-orphan",
        order_by="ItineraryPlace.visit_order",
    )

    @property
    def total_duration_minutes(self) -> int:
        return sum(item.estimated_duration or 0 for item in self.items)

    @property
    def total_duration_label(self) -> str:
        total = self.total_duration_minutes
        if total <= 0:
            return "Não definido"
        hours, minutes = divmod(total, 60)
        if hours and minutes:
            return f"{hours}h {minutes}min"
        if hours:
            return f"{hours}h"
        return f"{minutes}min"

    def __repr__(self):
        return f"<Itinerary {self.title}>"


class ItineraryPlace(db.Model):
    """Locais dentro de um roteiro com ordem e duração estimada (V3)."""

    __tablename__ = "itinerary_places"

    id = db.Column(db.Integer, primary_key=True)
    itinerary_id = db.Column(db.Integer, db.ForeignKey("itineraries.id"), nullable=False, index=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False, index=True)
    visit_order = db.Column(db.Integer, nullable=False, default=1)
    estimated_duration = db.Column(db.Integer, nullable=False, default=60)  # minutos
    notes = db.Column(db.String(255), default="")

    itinerary = db.relationship("Itinerary", back_populates="items")
    place = db.relationship("Place", back_populates="itinerary_items")
