from app.extensions import db
from app.models.category import utcnow


class Partner(db.Model):
    """Parceiros comerciais do marketplace (V5)."""

    __tablename__ = "partners"

    BUSINESS_TYPES = [
        ("agencia", "Agência de Turismo"),
        ("guia", "Guia Turístico"),
        ("restaurante", "Restaurante"),
        ("hotel", "Hotel / Pousada"),
        ("transporte", "Transporte Turístico"),
        ("passeios", "Organizador de Passeios"),
    ]

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    business_name = db.Column(db.String(150), nullable=False)
    business_type = db.Column(db.String(50), nullable=False, default="agencia")
    description = db.Column(db.Text, nullable=False, default="")
    document_number = db.Column(db.String(30), nullable=False, default="")
    phone = db.Column(db.String(50), default="")
    email = db.Column(db.String(150), default="")
    website = db.Column(db.String(255), default="")
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending | approved | rejected
    created_at = db.Column(db.DateTime, default=utcnow)

    user = db.relationship("User", back_populates="partner_profile")
    services = db.relationship(
        "Service", back_populates="partner", cascade="all, delete-orphan", lazy="dynamic"
    )

    @property
    def business_type_label(self) -> str:
        mapping = dict(self.BUSINESS_TYPES)
        return mapping.get(self.business_type, self.business_type.title())

    @property
    def average_rating(self) -> float:
        ratings = []
        for s in self.services.all():
            for r in s.reviews.all():
                ratings.append(r.rating)
        if not ratings:
            return 0.0
        return round(sum(ratings) / len(ratings), 1)


class Service(db.Model):
    """Serviços e passeios comercializados por parceiros (V5)."""

    __tablename__ = "services"

    id = db.Column(db.Integer, primary_key=True)
    partner_id = db.Column(db.Integer, db.ForeignKey("partners.id"), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    service_type = db.Column(db.String(50), default="Passeio")
    price = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    max_participants = db.Column(db.Integer, nullable=False, default=12)
    available_days = db.Column(db.String(120), default="Todos os dias")
    duration = db.Column(db.String(80), default="3 horas")
    meeting_point = db.Column(db.String(200), default="Centro Histórico")
    image = db.Column(db.String(255), default="")
    status = db.Column(db.String(20), nullable=False, default="active")  # active | paused | archived
    created_at = db.Column(db.DateTime, default=utcnow)

    partner = db.relationship("Partner", back_populates="services")
    reservations = db.relationship(
        "Reservation", back_populates="service", cascade="all, delete-orphan", lazy="dynamic"
    )
    reviews = db.relationship(
        "PartnerReview", back_populates="service", cascade="all, delete-orphan", lazy="dynamic"
    )

    @property
    def image_url(self) -> str:
        if not self.image:
            return "/static/img/places/passeio-padrao.svg"
        if self.image.startswith(("http://", "https://", "/")):
            return self.image
        return f"/static/uploads/{self.image}"

    @property
    def price_label(self) -> str:
        return f"R$ {float(self.price):.2f}".replace(".", ",")

    @property
    def average_rating(self) -> float:
        vals = [r.rating for r in self.reviews.all()]
        if not vals:
            return 0.0
        return round(sum(vals) / len(vals), 1)
