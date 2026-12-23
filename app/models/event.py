from app.extensions import db
from app.models.category import utcnow


class Event(db.Model):
    """Eventos culturais de São Luís (V3)."""

    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    location = db.Column(db.String(255), nullable=False, default="")
    neighborhood = db.Column(db.String(100), default="Centro")
    start_date = db.Column(db.DateTime, nullable=False, index=True)
    end_date = db.Column(db.DateTime, nullable=True)
    price = db.Column(db.Numeric(10, 2), default=0)
    is_free = db.Column(db.Boolean, default=True)
    image = db.Column(db.String(255), default="")
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True, index=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    category = db.relationship("Category", back_populates="events")

    @property
    def image_url(self) -> str:
        if not self.image:
            return "/static/img/places/evento-padrao.svg"
        if self.image.startswith(("http://", "https://", "/")):
            return self.image
        return f"/static/uploads/{self.image}"

    @property
    def price_label(self) -> str:
        if self.is_free or not self.price or float(self.price) <= 0:
            return "Entrada gratuita"
        return f"R$ {float(self.price):.2f}".replace(".", ",")

    def __repr__(self):
        return f"<Event {self.title}>"
