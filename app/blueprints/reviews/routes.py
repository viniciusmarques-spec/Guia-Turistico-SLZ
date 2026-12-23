from datetime import datetime, timezone
from flask import Blueprint, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Place, Review, Report, Service, PartnerReview
from app.forms import ReviewForm

reviews_bp = Blueprint("reviews", __name__)


@reviews_bp.route("/locais/<int:place_id>", methods=["POST"])
@login_required
def create_review(place_id):
    place = db.get_or_404(Place, place_id)
    form = ReviewForm()
    if form.validate_on_submit():
        existing = Review.query.filter_by(user_id=current_user.id, place_id=place.id).first()
        if existing:
            existing.rating = form.rating.data
            existing.comment = form.comment.data.strip()
            existing.status = "approved"
            flash("Sua avaliação foi atualizada!", "success")
        else:
            db.session.add(
                Review(
                    user_id=current_user.id,
                    place_id=place.id,
                    rating=form.rating.data,
                    comment=form.comment.data.strip(),
                    status="approved",
                )
            )
            flash("Avaliação publicada com sucesso! Obrigado por contribuir.", "success")
        db.session.commit()
    else:
        flash("Preencha a nota (1 a 5) e um comentário com pelo menos 5 caracteres.", "danger")
    return redirect(url_for("places.detail", place_id=place.id))


@reviews_bp.route("/<int:review_id>/excluir", methods=["POST"])
@login_required
def delete_review(review_id):
    review = db.get_or_404(Review, review_id)
    if review.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    place_id = review.place_id
    db.session.delete(review)
    db.session.commit()
    flash("Avaliação removida.", "info")
    return redirect(url_for("places.detail", place_id=place_id))


@reviews_bp.route("/<int:review_id>/denunciar", methods=["POST"])
@login_required
def report_review(review_id):
    review = db.get_or_404(Review, review_id)
    reason = (request.form.get("reason") or "Conteúdo impróprio").strip()
    db.session.add(
        Report(
            user_id=current_user.id,
            review_id=review.id,
            place_id=review.place_id,
            reason=reason,
        )
    )
    db.session.commit()
    flash("Avaliação denunciada. Nossa equipe irá moderá-la.", "success")
    return redirect(url_for("places.detail", place_id=review.place_id))


@reviews_bp.route("/servicos/<int:service_id>", methods=["POST"])
@login_required
def create_service_review(service_id):
    service = db.get_or_404(Service, service_id)
    rating = request.form.get("rating", type=int)
    comment = (request.form.get("comment") or "").strip()
    if not rating or not (1 <= rating <= 5) or len(comment) < 5:
        flash("Informe uma nota de 1 a 5 e um comentário válido.", "danger")
        return redirect(url_for("partners.service_detail", service_id=service.id))
    db.session.add(
        PartnerReview(
            user_id=current_user.id,
            service_id=service.id,
            rating=rating,
            comment=comment,
        )
    )
    db.session.commit()
    flash("Avaliação do passeio publicada!", "success")
    return redirect(url_for("partners.service_detail", service_id=service.id))


@reviews_bp.route("/servicos/responder/<int:review_id>", methods=["POST"])
@login_required
def reply_service_review(review_id):
    review = db.get_or_404(PartnerReview, review_id)
    if not (
        current_user.is_admin
        or (current_user.partner_profile and current_user.partner_profile.id == review.service.partner_id)
    ):
        abort(403)
    reply = (request.form.get("reply") or "").strip()
    if not reply:
        flash("A resposta não pode ficar vazia.", "warning")
    else:
        review.partner_reply = reply
        review.replied_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
        flash("Resposta enviada com sucesso!", "success")
    return redirect(url_for("partners.service_detail", service_id=review.service_id))
