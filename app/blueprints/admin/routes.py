from flask import Blueprint, render_template, redirect, url_for, flash, request
from sqlalchemy import func

from app.extensions import db
from app.models import (
    Category,
    Place,
    User,
    Review,
    Itinerary,
    Event,
    Report,
    PlaceView,
    Partner,
    Reservation,
    Payment,
)
from app.forms import CategoryForm, PlaceForm, EventForm
from app.services.uploads import admin_required, slugify, save_uploaded_image, delete_uploaded_image
from app.services.maps import geocode_address
from app.services.notification import notify_user, notify_all_users

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
@admin_required
def dashboard():
    total_users = User.query.count()
    total_places = Place.query.count()
    total_reviews = Review.query.count()
    total_itineraries = Itinerary.query.count()
    total_events = Event.query.count()
    pending_partners = Partner.query.filter_by(status="pending").count()
    open_reports = Report.query.filter_by(status="open").count()
    total_reservations = Reservation.query.count()
    total_revenue = (
        db.session.query(func.coalesce(func.sum(Payment.amount), 0))
        .filter(Payment.status == "approved")
        .scalar()
    )

    top_viewed = (
        db.session.query(Place.name, func.count(PlaceView.id).label("views"))
        .outerjoin(PlaceView, Place.id == PlaceView.place_id)
        .group_by(Place.id, Place.name)
        .order_by(func.count(PlaceView.id).desc())
        .limit(6)
        .all()
    )
    top_rated = (
        db.session.query(
            Place.name,
            func.avg(Review.rating).label("avg_rating"),
            func.count(Review.id).label("total"),
        )
        .join(Review, Place.id == Review.place_id)
        .filter(Review.status == "approved")
        .group_by(Place.id, Place.name)
        .order_by(func.avg(Review.rating).desc(), func.count(Review.id).desc())
        .limit(6)
        .all()
    )
    popular_categories = (
        db.session.query(Category.name, func.count(Place.id).label("count"))
        .outerjoin(Place, Category.id == Place.category_id)
        .group_by(Category.id, Category.name)
        .order_by(func.count(Place.id).desc())
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        metrics={
            "users": total_users,
            "places": total_places,
            "reviews": total_reviews,
            "itineraries": total_itineraries,
            "events": total_events,
            "pending_partners": pending_partners,
            "open_reports": open_reports,
            "reservations": total_reservations,
            "revenue": float(total_revenue or 0),
        },
        top_viewed=top_viewed,
        top_rated=top_rated,
        popular_categories=popular_categories,
    )


# ---- V1: Categorias ----
@admin_bp.route("/categorias")
@admin_required
def categories():
    items = Category.query.order_by(Category.name.asc()).all()
    return render_template("admin/categories.html", categories=items)


@admin_bp.route("/categorias/nova", methods=["GET", "POST"])
@admin_required
def create_category():
    form = CategoryForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        slug = slugify(name)
        if Category.query.filter((Category.name == name) | (Category.slug == slug)).first():
            flash("Já existe uma categoria com esse nome.", "warning")
        else:
            db.session.add(
                Category(
                    name=name,
                    slug=slug,
                    description=(form.description.data or "").strip(),
                    icon=(form.icon.data or "bi-geo-alt").strip(),
                )
            )
            db.session.commit()
            flash("Categoria cadastrada com sucesso!", "success")
            return redirect(url_for("admin.categories"))
    return render_template("admin/category_form.html", form=form, category=None)


@admin_bp.route("/categorias/<int:category_id>/editar", methods=["GET", "POST"])
@admin_required
def edit_category(category_id):
    category = db.get_or_404(Category, category_id)
    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        category.name = form.name.data.strip()
        category.slug = slugify(category.name)
        category.description = (form.description.data or "").strip()
        category.icon = (form.icon.data or "bi-geo-alt").strip()
        db.session.commit()
        flash("Categoria atualizada.", "success")
        return redirect(url_for("admin.categories"))
    return render_template("admin/category_form.html", form=form, category=category)


@admin_bp.route("/categorias/<int:category_id>/excluir", methods=["POST"])
@admin_required
def delete_category(category_id):
    category = db.get_or_404(Category, category_id)
    if category.places.count() > 0:
        flash("Não é possível excluir uma categoria que possui pontos turísticos vinculados.", "warning")
        return redirect(url_for("admin.categories"))
    db.session.delete(category)
    db.session.commit()
    flash("Categoria excluída.", "info")
    return redirect(url_for("admin.categories"))


# ---- V1: Pontos Turísticos ----
@admin_bp.route("/locais")
@admin_required
def places():
    items = Place.query.order_by(Place.created_at.desc()).all()
    return render_template("admin/places.html", places=items)


@admin_bp.route("/locais/novo", methods=["GET", "POST"])
@admin_required
def create_place():
    form = PlaceForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
    if form.validate_on_submit():
        filename = ""
        if form.image.data:
            try:
                filename = save_uploaded_image(form.image.data) or ""
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("admin/place_form.html", form=form, place=None)

        lat, lng = form.latitude.data, form.longitude.data
        if lat is None or lng is None:
            g_lat, g_lng = geocode_address(form.address.data)
            lat = lat if lat is not None else g_lat
            lng = lng if lng is not None else g_lng

        place = Place(
            name=form.name.data.strip(),
            category_id=form.category_id.data,
            description=form.description.data.strip(),
            address=form.address.data.strip(),
            neighborhood=(form.neighborhood.data or "Centro").strip(),
            region=form.region.data,
            opening_hours=(form.opening_hours.data or "Aberto todos os dias").strip(),
            entry_fee=(form.entry_fee.data or "Gratuito").strip(),
            phone=(form.phone.data or "").strip(),
            website=(form.website.data or "").strip(),
            instagram=(form.instagram.data or "").strip(),
            accessibility=(form.accessibility.data or "").strip(),
            latitude=lat,
            longitude=lng,
            is_featured=form.is_featured.data,
            image=filename,
        )
        db.session.add(place)
        db.session.commit()
        notify_all_users(
            "Novo local no Guia SLZ!",
            f"Descubra '{place.name}' no bairro {place.neighborhood}.",
            url_for("places.detail", place_id=place.id),
            commit=True,
        )
        flash("Ponto turístico cadastrado com sucesso!", "success")
        return redirect(url_for("admin.places"))
    return render_template("admin/place_form.html", form=form, place=None)


@admin_bp.route("/locais/<int:place_id>/editar", methods=["GET", "POST"])
@admin_required
def edit_place(place_id):
    place = db.get_or_404(Place, place_id)
    form = PlaceForm(obj=place)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
    if form.validate_on_submit():
        place.name = form.name.data.strip()
        place.category_id = form.category_id.data
        place.description = form.description.data.strip()
        place.address = form.address.data.strip()
        place.neighborhood = (form.neighborhood.data or "Centro").strip()
        place.region = form.region.data
        place.opening_hours = (form.opening_hours.data or "Aberto todos os dias").strip()
        place.entry_fee = (form.entry_fee.data or "Gratuito").strip()
        place.phone = (form.phone.data or "").strip()
        place.website = (form.website.data or "").strip()
        place.instagram = (form.instagram.data or "").strip()
        place.accessibility = (form.accessibility.data or "").strip()
        place.latitude = form.latitude.data
        place.longitude = form.longitude.data
        place.is_featured = form.is_featured.data
        if form.image.data:
            try:
                new_file = save_uploaded_image(form.image.data)
                if new_file:
                    delete_uploaded_image(place.image)
                    place.image = new_file
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("admin/place_form.html", form=form, place=place)
        db.session.commit()
        flash("Ponto turístico atualizado!", "success")
        return redirect(url_for("admin.places"))
    return render_template("admin/place_form.html", form=form, place=place)


@admin_bp.route("/locais/<int:place_id>/excluir", methods=["POST"])
@admin_required
def delete_place(place_id):
    place = db.get_or_404(Place, place_id)
    delete_uploaded_image(place.image)
    db.session.delete(place)
    db.session.commit()
    flash("Ponto turístico excluído.", "info")
    return redirect(url_for("admin.places"))


# ---- V3: Eventos ----
@admin_bp.route("/eventos")
@admin_required
def events():
    items = Event.query.order_by(Event.start_date.desc()).all()
    return render_template("admin/events.html", events=items)


@admin_bp.route("/eventos/novo", methods=["GET", "POST"])
@admin_required
def create_event():
    form = EventForm()
    form.category_id.choices = [(0, "Sem categoria")] + [
        (c.id, c.name) for c in Category.query.order_by(Category.name).all()
    ]
    if form.validate_on_submit():
        filename = ""
        if form.image.data:
            try:
                filename = save_uploaded_image(form.image.data) or ""
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("admin/event_form.html", form=form, event=None)
        event = Event(
            title=form.title.data.strip(),
            category_id=form.category_id.data or None,
            description=form.description.data.strip(),
            location=form.location.data.strip(),
            neighborhood=(form.neighborhood.data or "Centro").strip(),
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            is_free=form.is_free.data,
            price=0 if form.is_free.data else (form.price.data or 0),
            image=filename,
        )
        db.session.add(event)
        db.session.commit()
        flash("Evento cadastrado!", "success")
        return redirect(url_for("admin.events"))
    return render_template("admin/event_form.html", form=form, event=None)


@admin_bp.route("/eventos/<int:event_id>/excluir", methods=["POST"])
@admin_required
def delete_event(event_id):
    event = db.get_or_404(Event, event_id)
    delete_uploaded_image(event.image)
    db.session.delete(event)
    db.session.commit()
    flash("Evento excluído.", "info")
    return redirect(url_for("admin.events"))


# ---- V4: Moderação e Denúncias ----
@admin_bp.route("/moderacao")
@admin_required
def moderation():
    reports = Report.query.order_by(Report.created_at.desc()).all()
    reviews = Review.query.order_by(Review.created_at.desc()).limit(30).all()
    return render_template("admin/moderation.html", reports=reports, reviews=reviews)


@admin_bp.route("/moderacao/avaliacoes/<int:review_id>/<status>", methods=["POST"])
@admin_required
def set_review_status(review_id, status):
    if status not in {"approved", "pending", "rejected"}:
        flash("Status inválido.", "danger")
        return redirect(url_for("admin.moderation"))
    review = db.get_or_404(Review, review_id)
    review.status = status
    db.session.commit()
    flash(f"Avaliação marcada como '{status}'.", "success")
    return redirect(url_for("admin.moderation"))


@admin_bp.route("/moderacao/denuncias/<int:report_id>/<status>", methods=["POST"])
@admin_required
def set_report_status(report_id, status):
    if status not in {"open", "resolved", "dismissed"}:
        flash("Status inválido.", "danger")
        return redirect(url_for("admin.moderation"))
    report = db.get_or_404(Report, report_id)
    report.status = status
    db.session.commit()
    flash("Status da denúncia atualizado.", "success")
    return redirect(url_for("admin.moderation"))


# ---- V5: Aprovação de Parceiros ----
@admin_bp.route("/parceiros")
@admin_required
def partners():
    items = Partner.query.order_by(Partner.created_at.desc()).all()
    return render_template("admin/partners.html", partners=items)


@admin_bp.route("/parceiros/<int:partner_id>/<status>", methods=["POST"])
@admin_required
def set_partner_status(partner_id, status):
    if status not in {"approved", "rejected", "pending"}:
        flash("Status inválido.", "danger")
        return redirect(url_for("admin.partners"))
    partner = db.get_or_404(Partner, partner_id)
    partner.status = status
    if status == "approved" and partner.user.role == "tourist":
        partner.user.role = "partner"
    notify_user(
        partner.user_id,
        "Atualização do cadastro de parceiro",
        f"O status de '{partner.business_name}' foi atualizado para: {status}.",
        url_for("partners.dashboard" if status == "approved" else "partners.apply"),
    )
    db.session.commit()
    flash(f"Parceiro '{partner.business_name}' atualizado para {status}.", "success")
    return redirect(url_for("admin.partners"))


# ---- Usuários ----
@admin_bp.route("/usuarios")
@admin_required
def users():
    items = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=items)
