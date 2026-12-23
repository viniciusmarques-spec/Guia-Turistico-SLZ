from flask_login import UserMixin
from app.extensions import db, bcrypt, login_manager
from app.models.category import utcnow


class User(UserMixin, db.Model):
    """Usuários da plataforma: turistas, parceiros e administradores (V2–V5)."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="tourist")  # tourist | partner | admin
    bio = db.Column(db.Text, default="")
    city = db.Column(db.String(100), default="")
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow, index=True)

    reviews = db.relationship(
        "Review", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )
    partner_reviews = db.relationship(
        "PartnerReview", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )
    favorites = db.relationship(
        "Favorite", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )
    itineraries = db.relationship(
        "Itinerary", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )
    preferences = db.relationship(
        "UserPreference", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )
    notifications = db.relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )
    reports = db.relationship(
        "Report", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )
    partner_profile = db.relationship(
        "Partner", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    reservations = db.relationship(
        "Reservation", back_populates="user", cascade="all, delete-orphan", lazy="dynamic"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    @property
    def is_active(self) -> bool:
        return bool(self.active)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_partner(self) -> bool:
        return self.role == "partner" or (
            self.partner_profile is not None and self.partner_profile.status == "approved"
        )

    @property
    def unread_notifications_count(self) -> int:
        return self.notifications.filter_by(read=False).count()

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class UserPreference(db.Model):
    """Preferências de categoria do turista para recomendações (V4)."""

    __tablename__ = "user_preferences"
    __table_args__ = (
        db.UniqueConstraint("user_id", "category_id", name="uq_user_category_pref"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True)
    preference_level = db.Column(db.Integer, nullable=False, default=3)  # 1 a 5

    user = db.relationship("User", back_populates="preferences")
    category = db.relationship("Category", back_populates="preferences")


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
