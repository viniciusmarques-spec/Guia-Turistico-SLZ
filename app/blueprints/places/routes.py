from flask import Blueprint, render_template, request, current_app, redirect, url_for, flash
from flask_login import current_user, login_required
from sqlalchemy import func, or_

from app.extensions import db
from app.models import Place, Category, Review, PlaceView, Itinerary, Report
from app.forms import ReviewForm
from app.services.maps import find_nearby_places

places_bp = Blueprint("places", __name__)


@places_bp.route("/")
def list_places():
    q = request.args.get("q", "").strip()
    category_id = request.args.get("categoria", type=int)
    neighborhood = request.args.get("bairro", "").strip()
    region = request.args.get("regiao", "").strip()
    sort = request.args.get("ordenar", "avaliacao").strip()
    page = request.args.get("page", 1, type=int)

    avg_subq = (
        db.session.query(
            Review.place_id,
            func.avg(Review.rating).label("avg_rating"),
            func.count(Review.id).label("rev_count"),
        )
        .filter(Review.status == "approved")
        .group_by(Review.place_id)
        .subquery()
    )

    query = db.session.query(Place).outerjoin(avg_subq, Place.id == avg_subq.c.place_id)

    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(
                Place.name.ilike(pattern),
                Place.description.ilike(pattern),
                Place.neighborhood.ilike(pattern),
                Place.address.ilike(pattern),
            )
        )
    if category_id:
        query = query.filter(Place.category_id == category_id)
    if neighborhood:
        query = query.filter(Place.neighborhood == neighborhood)
    if region:
        query = query.filter(Place.region == region)

    if sort == "nome":
        query = query.order_by(Place.name.asc())
    elif sort == "recentes":
        query = query.order_by(Place.created_at.desc())
    elif sort == "destaque":
        query = query.order_by(Place.is_featured.desc(), func.coalesce(avg_subq.c.avg_rating, 0).desc())
    else:
        query = query.order_by(
            func.coalesce(avg_subq.c.avg_rating, 0).desc(),
            func.coalesce(avg_subq.c.rev_count, 0).desc(),
            Place.name.asc(),
        )

    pagination = query.paginate(
        page=page,
        per_page=current_app.config.get("PLACES_PER_PAGE", 9),
        error_out=False,
    )

    categories = Category.query.order_by(Category.name.asc()).all()
    neighborhoods = [
        row[0]
        for row in db.session.query(Place.neighborhood)
        .filter(Place.neighborhood != "")
        .distinct()
        .order_by(Place.neighborhood.asc())
        .all()
    ]
    regions = [
        row[0]
        for row in db.session.query(Place.region)
        .filter(Place.region != "")
        .distinct()
        .order_by(Place.region.asc())
        .all()
    ]

    return render_template(
        "places/list.html",
        places=pagination.items,
        pagination=pagination,
        categories=categories,
        neighborhoods=neighborhoods,
        regions=regions,
        filters={
            "q": q,
            "categoria": category_id,
            "bairro": neighborhood,
            "regiao": region,
            "ordenar": sort,
        },
    )


@places_bp.route("/<int:place_id>")
def detail(place_id):
    place = db.get_or_404(Place, place_id)

    # V4 — Registrar visualização do ponto turístico
    db.session.add(
        PlaceView(
            user_id=current_user.id if current_user.is_authenticated else None,
            place_id=place.id,
        )
    )
    db.session.commit()

    reviews = (
        Review.query.filter_by(place_id=place.id, status="approved")
        .order_by(Review.created_at.desc())
        .all()
    )
    review_form = ReviewForm()
    is_favorited = place.is_favorited_by(current_user)
    nearby = find_nearby_places(place, Place.query.all(), limit=4)

    user_itineraries = []
    if current_user.is_authenticated:
        user_itineraries = (
            Itinerary.query.filter_by(user_id=current_user.id)
            .order_by(Itinerary.created_at.desc())
            .all()
        )

    return render_template(
        "places/detail.html",
        place=place,
        reviews=reviews,
        review_form=review_form,
        is_favorited=is_favorited,
        nearby=nearby,
        user_itineraries=user_itineraries,
    )


@places_bp.route("/<int:place_id>/denunciar", methods=["POST"])
@login_required
def report_place(place_id):
    place = db.get_or_404(Place, place_id)
    reason = (request.form.get("reason") or "").strip()
    if len(reason) < 5:
        flash("Descreva brevemente o problema encontrado.", "warning")
        return redirect(url_for("places.detail", place_id=place.id))
    db.session.add(Report(user_id=current_user.id, place_id=place.id, reason=reason))
    db.session.commit()
    flash("Obrigado! Sua denúncia foi enviada para análise da equipe.", "success")
    return redirect(url_for("places.detail", place_id=place.id))
