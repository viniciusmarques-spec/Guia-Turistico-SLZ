from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Favorite, Place

favorites_bp = Blueprint("favorites", __name__)


@favorites_bp.route("/")
@login_required
def list_favorites():
    favorites = (
        Favorite.query.filter_by(user_id=current_user.id)
        .order_by(Favorite.created_at.desc())
        .all()
    )
    return render_template("favorites/list.html", favorites=favorites)


@favorites_bp.route("/toggle/<int:place_id>", methods=["POST"])
@login_required
def toggle(place_id):
    place = db.get_or_404(Place, place_id)
    existing = Favorite.query.filter_by(user_id=current_user.id, place_id=place.id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        favorited = False
        message = f"'{place.name}' removido dos favoritos."
    else:
        db.session.add(Favorite(user_id=current_user.id, place_id=place.id))
        db.session.commit()
        favorited = True
        message = f"'{place.name}' adicionado aos seus favoritos!"

    if request.accept_mimetypes.best == "application/json" or request.is_json:
        return jsonify({"favorited": favorited, "message": message})

    flash(message, "success" if favorited else "info")
    next_url = request.referrer or url_for("places.detail", place_id=place.id)
    return redirect(next_url)
