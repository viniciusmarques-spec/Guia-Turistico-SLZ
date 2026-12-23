from app.extensions import db
from app.models.category import utcnow


class Place(db.Model):
    """Pontos turísticos de São Luís (V1 base + V2 extras + V3 geolocalização)."""

    __tablename__ = "places"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    address = db.Column(db.String(255), nullable=False, default="")
    opening_hours = db.Column(db.String(150), default="Aberto todos os dias")
    image = db.Column(db.String(255), default="")
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True
    )

    # V2 — Informações complementares
    neighborhood = db.Column(db.String(100), default="Centro", index=True)
    region = db.Column(db.String(100), default="Centro Histórico", index=True)
    phone = db.Column(db.String(50), default="")
    website = db.Column(db.String(255), default="")
    instagram = db.Column(db.String(100), default="")
    accessibility = db.Column(db.String(200), default="")
    entry_fee = db.Column(db.String(100), default="Gratuito")

    # V3 — Coordenadas para mapa interativo (Leaflet / OpenStreetMap)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    category = db.relationship("Category", back_populates="places")
    reviews = db.relationship(
        "Review",
        back_populates="place",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    favorites = db.relationship(
        "Favorite",
        back_populates="place",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    itinerary_items = db.relationship(
        "ItineraryPlace",
        back_populates="place",
        cascade="all, delete-orphan",
    )
    views = db.relationship(
        "PlaceView",
        back_populates="place",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    @property
    def approved_reviews_query(self):
        from app.models.review import Review
        return self.reviews.filter_by(status="approved")

    @property
    def average_rating(self) -> float:
        vals = [r.rating for r in self.approved_reviews_query.all()]
        if not vals:
            return 0.0
        return round(sum(vals) / len(vals), 1)

    @property
    def review_count(self) -> int:
        return self.approved_reviews_query.count()

    @property
    def view_count(self) -> int:
        return self.views.count()

    def is_favorited_by(self, user) -> bool:
        if not user or not getattr(user, "is_authenticated", False):
            return False
        return self.favorites.filter_by(user_id=user.id).first() is not None

    @property
    def image_url(self) -> str:
        if not self.image:
            return "/static/img/places/placeholder.svg?v=2"
        if self.image.startswith("/static/img/") and "?" not in self.image:
            return f"{self.image}?v=2"
        if self.image.startswith(("http://", "https://", "/")):
            return self.image
        return f"/static/uploads/{self.image}"

    def to_map_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category.name if self.category else "",
            "category_icon": self.category.icon if self.category else "bi-geo-alt",
            "neighborhood": self.neighborhood,
            "region": self.region,
            "address": self.address,
            "opening_hours": self.opening_hours,
            "image_url": self.image_url,
            "rating": self.average_rating,
            "review_count": self.review_count,
            "lat": self.latitude,
            "lng": self.longitude,
            "url": f"/locais/{self.id}",
        }

    def __repr__(self):
        return f"<Place {self.name}>"
