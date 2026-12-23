from decimal import Decimal
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Service, Reservation
from app.forms import ReservationForm
from app.services.payment import process_payment, refund_payment
from app.services.notification import notify_user

reservations_bp = Blueprint("reservations", __name__)


@reservations_bp.route("/")
@login_required
def my_reservations():
    reservations = (
        Reservation.query.filter_by(user_id=current_user.id)
        .order_by(Reservation.created_at.desc())
        .all()
    )
    return render_template("reservations/list.html", reservations=reservations)


@reservations_bp.route("/servicos/<int:service_id>/reservar", methods=["POST"])
@login_required
def create_reservation(service_id):
    service = db.get_or_404(Service, service_id)
    form = ReservationForm()
    if form.validate_on_submit():
        participants = form.participants.data
        if participants > service.max_participants:
            flash(f"Este passeio comporta no máximo {service.max_participants} participantes por saída.", "warning")
            return redirect(url_for("partners.service_detail", service_id=service.id))

        total = Decimal(service.price) * Decimal(participants)
        reservation = Reservation(
            user_id=current_user.id,
            service_id=service.id,
            reservation_date=form.reservation_date.data,
            participants=participants,
            total_price=total,
            status="pending",
            notes=(form.notes.data or "").strip(),
        )
        db.session.add(reservation)
        db.session.commit()
        flash("Reserva criada! Finalize o pagamento para confirmar sua vaga.", "success")
        return redirect(url_for("reservations.checkout", reservation_id=reservation.id))

    flash("Verifique a data e a quantidade de participantes.", "danger")
    return redirect(url_for("partners.service_detail", service_id=service.id))


@reservations_bp.route("/<int:reservation_id>/pagamento", methods=["GET", "POST"])
@login_required
def checkout(reservation_id):
    reservation = db.get_or_404(Reservation, reservation_id)
    if reservation.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    if request.method == "POST":
        method = request.form.get("payment_method", "pix")
        payment = process_payment(reservation, method)
        notify_user(
            reservation.user_id,
            "Reserva confirmada!",
            f"Pagamento {payment.transaction_id} aprovado para '{reservation.service.title}'.",
            url_for("reservations.my_reservations"),
        )
        if reservation.service.partner and reservation.service.partner.user_id:
            notify_user(
                reservation.service.partner.user_id,
                "Nova reserva confirmada",
                f"{current_user.name} reservou '{reservation.service.title}' ({reservation.participants} pessoa(s)).",
                url_for("partners.dashboard"),
            )
        db.session.commit()
        flash(f"Pagamento aprovado! Transação: {payment.transaction_id}", "success")
        return redirect(url_for("reservations.my_reservations"))

    return render_template("reservations/checkout.html", reservation=reservation)


@reservations_bp.route("/<int:reservation_id>/cancelar", methods=["POST"])
@login_required
def cancel(reservation_id):
    reservation = db.get_or_404(Reservation, reservation_id)
    if reservation.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    if reservation.status == "cancelled":
        flash("Esta reserva já está cancelada.", "info")
        return redirect(url_for("reservations.my_reservations"))
    refunded = refund_payment(reservation)
    notify_user(
        reservation.user_id,
        "Reserva cancelada",
        f"Sua reserva para '{reservation.service.title}' foi cancelada."
        + (" O reembolso foi registrado." if refunded else ""),
        url_for("reservations.my_reservations"),
    )
    db.session.commit()
    flash(
        "Reserva cancelada e reembolso registrado." if refunded else "Reserva cancelada com sucesso.",
        "info",
    )
    return redirect(url_for("reservations.my_reservations"))
