from app.extensions import db
from app.models.category import utcnow


class Reservation(db.Model):
    """Reservas de passeios e serviços turísticos (V5)."""

    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    service_id = db.Column(db.Integer, db.ForeignKey("services.id"), nullable=False, index=True)
    reservation_date = db.Column(db.Date, nullable=False, index=True)
    participants = db.Column(db.Integer, nullable=False, default=1)
    total_price = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending | confirmed | cancelled | completed
    notes = db.Column(db.String(255), default="")
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    user = db.relationship("User", back_populates="reservations")
    service = db.relationship("Service", back_populates="reservations")
    payment = db.relationship(
        "Payment", back_populates="reservation", uselist=False, cascade="all, delete-orphan"
    )

    @property
    def total_price_label(self) -> str:
        return f"R$ {float(self.total_price):.2f}".replace(".", ",")

    @property
    def status_label(self) -> str:
        return {
            "pending": "Aguardando pagamento",
            "confirmed": "Confirmada",
            "cancelled": "Cancelada",
            "completed": "Concluída",
        }.get(self.status, self.status)

    @property
    def status_badge(self) -> str:
        return {
            "pending": "warning",
            "confirmed": "success",
            "cancelled": "secondary",
            "completed": "info",
        }.get(self.status, "secondary")


class Payment(db.Model):
    """Transações financeiras das reservas (V5)."""

    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey("reservations.id"), nullable=False, unique=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(40), nullable=False, default="pix")  # pix | card | stripe_test
    transaction_id = db.Column(db.String(120), nullable=False, unique=True)
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending | approved | refunded | failed
    created_at = db.Column(db.DateTime, default=utcnow)

    reservation = db.relationship("Reservation", back_populates="payment")
