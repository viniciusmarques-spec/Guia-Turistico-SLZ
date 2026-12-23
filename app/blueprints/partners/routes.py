from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Partner, Service, Reservation, PartnerReview
from app.forms import PartnerApplyForm, ServiceForm, ReservationForm
from app.services.uploads import save_uploaded_image, delete_uploaded_image
from app.services.uploads import partner_required

partners_bp = Blueprint("partners", __name__)


@partners_bp.route("/")
def marketplace():
    q = request.args.get("q", "").strip()
    service_type = request.args.get("tipo", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Service.query.join(Partner).filter(
        Service.status == "active", Partner.status == "approved"
    )
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            Service.title.ilike(pattern)
            | Service.description.ilike(pattern)
            | Partner.business_name.ilike(pattern)
        )
    if service_type:
        query = query.filter(Service.service_type == service_type)

    pagination = query.order_by(Service.created_at.desc()).paginate(
        page=page,
        per_page=current_app.config.get("SERVICES_PER_PAGE", 9),
        error_out=False,
    )
    service_types = [
        row[0]
        for row in db.session.query(Service.service_type).distinct().order_by(Service.service_type).all()
    ]
    return render_template(
        "partners/marketplace.html",
        services=pagination.items,
        pagination=pagination,
        service_types=service_types,
        filters={"q": q, "tipo": service_type},
    )


@partners_bp.route("/servicos/<int:service_id>")
def service_detail(service_id):
    service = db.get_or_404(Service, service_id)
    form = ReservationForm()
    reviews = (
        PartnerReview.query.filter_by(service_id=service.id)
        .order_by(PartnerReview.created_at.desc())
        .all()
    )
    return render_template(
        "partners/service_detail.html",
        service=service,
        form=form,
        reviews=reviews,
    )


@partners_bp.route("/cadastro", methods=["GET", "POST"])
@login_required
def apply():
    existing = current_user.partner_profile
    form = PartnerApplyForm(obj=existing)
    if form.validate_on_submit():
        if existing:
            existing.business_name = form.business_name.data.strip()
            existing.business_type = form.business_type.data
            existing.document_number = form.document_number.data.strip()
            existing.phone = form.phone.data.strip()
            existing.email = form.email.data.strip()
            existing.website = (form.website.data or "").strip()
            existing.description = form.description.data.strip()
            flash("Dados do parceiro atualizados.", "success")
        else:
            partner = Partner(
                user_id=current_user.id,
                business_name=form.business_name.data.strip(),
                business_type=form.business_type.data,
                document_number=form.document_number.data.strip(),
                phone=form.phone.data.strip(),
                email=form.email.data.strip(),
                website=(form.website.data or "").strip(),
                description=form.description.data.strip(),
                status="pending",
            )
            db.session.add(partner)
            flash("Solicitação enviada! Um administrador analisará seu cadastro em breve.", "success")
        db.session.commit()
        return redirect(url_for("partners.apply"))
    return render_template("partners/apply.html", form=form, partner=existing)


@partners_bp.route("/painel")
@partner_required
def dashboard():
    partner = current_user.partner_profile
    if not partner and current_user.is_admin:
        partners = Partner.query.order_by(Partner.created_at.desc()).all()
        return render_template("partners/admin_overview.html", partners=partners)
    if not partner:
        return redirect(url_for("partners.apply"))

    services = partner.services.order_by(Service.created_at.desc()).all()
    service_ids = [s.id for s in services]
    reservations = (
        Reservation.query.filter(Reservation.service_id.in_(service_ids))
        .order_by(Reservation.created_at.desc())
        .all()
        if service_ids
        else []
    )
    revenue = sum(
        float(r.total_price) for r in reservations if r.status in {"confirmed", "completed"}
    )
    return render_template(
        "partners/dashboard.html",
        partner=partner,
        services=services,
        reservations=reservations,
        revenue=revenue,
    )


@partners_bp.route("/painel/servicos/novo", methods=["GET", "POST"])
@partner_required
def create_service():
    partner = current_user.partner_profile
    if not partner:
        flash("Cadastre seu estabelecimento primeiro.", "warning")
        return redirect(url_for("partners.apply"))
    form = ServiceForm()
    if form.validate_on_submit():
        filename = ""
        if form.image.data:
            try:
                filename = save_uploaded_image(form.image.data) or ""
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("partners/service_form.html", form=form, service=None)
        service = Service(
            partner_id=partner.id,
            title=form.title.data.strip(),
            service_type=form.service_type.data,
            description=form.description.data.strip(),
            price=form.price.data,
            max_participants=form.max_participants.data,
            available_days=form.available_days.data.strip(),
            duration=form.duration.data.strip(),
            meeting_point=(form.meeting_point.data or "").strip(),
            status=form.status.data,
            image=filename,
        )
        db.session.add(service)
        db.session.commit()
        flash("Serviço cadastrado com sucesso no Marketplace!", "success")
        return redirect(url_for("partners.dashboard"))
    return render_template("partners/service_form.html", form=form, service=None)


@partners_bp.route("/painel/servicos/<int:service_id>/editar", methods=["GET", "POST"])
@partner_required
def edit_service(service_id):
    service = db.get_or_404(Service, service_id)
    if not current_user.is_admin and (
        not current_user.partner_profile or service.partner_id != current_user.partner_profile.id
    ):
        abort(403)
    form = ServiceForm(obj=service)
    if form.validate_on_submit():
        service.title = form.title.data.strip()
        service.service_type = form.service_type.data
        service.description = form.description.data.strip()
        service.price = form.price.data
        service.max_participants = form.max_participants.data
        service.available_days = form.available_days.data.strip()
        service.duration = form.duration.data.strip()
        service.meeting_point = (form.meeting_point.data or "").strip()
        service.status = form.status.data
        if form.image.data:
            try:
                new_file = save_uploaded_image(form.image.data)
                if new_file:
                    delete_uploaded_image(service.image)
                    service.image = new_file
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("partners/service_form.html", form=form, service=service)
        db.session.commit()
        flash("Serviço atualizado.", "success")
        return redirect(url_for("partners.dashboard"))
    return render_template("partners/service_form.html", form=form, service=service)


@partners_bp.route("/painel/servicos/<int:service_id>/excluir", methods=["POST"])
@partner_required
def delete_service(service_id):
    service = db.get_or_404(Service, service_id)
    if not current_user.is_admin and (
        not current_user.partner_profile or service.partner_id != current_user.partner_profile.id
    ):
        abort(403)
    delete_uploaded_image(service.image)
    db.session.delete(service)
    db.session.commit()
    flash("Serviço removido.", "info")
    return redirect(url_for("partners.dashboard"))
