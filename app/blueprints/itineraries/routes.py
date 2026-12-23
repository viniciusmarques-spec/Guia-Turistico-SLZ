from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Itinerary, ItineraryPlace, Place
from app.forms import ItineraryForm
from app.services.notification import notify_user

itineraries_bp = Blueprint("itineraries", __name__)


def _check_owner(itinerary: Itinerary):
    if itinerary.user_id != current_user.id and not current_user.is_admin:
        abort(403)


@itineraries_bp.route("/")
@login_required
def list_itineraries():
    my_itineraries = (
        Itinerary.query.filter_by(user_id=current_user.id)
        .order_by(Itinerary.created_at.desc())
        .all()
    )
    public_itineraries = (
        Itinerary.query.filter(Itinerary.is_public.is_(True), Itinerary.user_id != current_user.id)
        .order_by(Itinerary.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template(
        "itineraries/list.html",
        itineraries=my_itineraries,
        public_itineraries=public_itineraries,
    )


@itineraries_bp.route("/novo", methods=["GET", "POST"])
@login_required
def create():
    form = ItineraryForm()
    if form.validate_on_submit():
        itinerary = Itinerary(
            user_id=current_user.id,
            title=form.title.data.strip(),
            description=(form.description.data or "").strip(),
            start_date=form.start_date.data,
            is_public=form.is_public.data,
        )
        db.session.add(itinerary)
        db.session.commit()
        notify_user(
            current_user.id,
            "Roteiro criado!",
            f"Seu roteiro '{itinerary.title}' está pronto. Adicione pontos turísticos!",
            url_for("itineraries.detail", itinerary_id=itinerary.id),
            commit=True,
        )
        flash("Roteiro criado com sucesso! Agora adicione pontos turísticos.", "success")
        return redirect(url_for("itineraries.detail", itinerary_id=itinerary.id))
    return render_template("itineraries/form.html", form=form, itinerary=None)


@itineraries_bp.route("/<int:itinerary_id>")
def detail(itinerary_id):
    itinerary = db.get_or_404(Itinerary, itinerary_id)
    is_owner = current_user.is_authenticated and (
        itinerary.user_id == current_user.id or current_user.is_admin
    )
    if not itinerary.is_public and not is_owner:
        abort(403)
    available_places = Place.query.order_by(Place.name.asc()).all()
    map_points = [
        {**item.place.to_map_dict(), "order": item.visit_order, "duration": item.estimated_duration}
        for item in itinerary.items
        if item.place and item.place.latitude is not None and item.place.longitude is not None
    ]
    return render_template(
        "itineraries/detail.html",
        itinerary=itinerary,
        is_owner=is_owner,
        available_places=available_places,
        map_points=map_points,
    )


@itineraries_bp.route("/<int:itinerary_id>/editar", methods=["GET", "POST"])
@login_required
def edit(itinerary_id):
    itinerary = db.get_or_404(Itinerary, itinerary_id)
    _check_owner(itinerary)
    form = ItineraryForm(obj=itinerary)
    if form.validate_on_submit():
        itinerary.title = form.title.data.strip()
        itinerary.description = (form.description.data or "").strip()
        itinerary.start_date = form.start_date.data
        itinerary.is_public = form.is_public.data
        db.session.commit()
        flash("Roteiro atualizado.", "success")
        return redirect(url_for("itineraries.detail", itinerary_id=itinerary.id))
    return render_template("itineraries/form.html", form=form, itinerary=itinerary)


@itineraries_bp.route("/<int:itinerary_id>/excluir", methods=["POST"])
@login_required
def delete(itinerary_id):
    itinerary = db.get_or_404(Itinerary, itinerary_id)
    _check_owner(itinerary)
    db.session.delete(itinerary)
    db.session.commit()
    flash("Roteiro excluído.", "info")
    return redirect(url_for("itineraries.list_itineraries"))


@itineraries_bp.route("/<int:itinerary_id>/adicionar", methods=["POST"])
@login_required
def add_place(itinerary_id):
    itinerary = db.get_or_404(Itinerary, itinerary_id)
    _check_owner(itinerary)
    place_id = request.form.get("place_id", type=int)
    duration = request.form.get("estimated_duration", 60, type=int)
    notes = (request.form.get("notes") or "").strip()
    place = db.get_or_404(Place, place_id)

    next_order = len(itinerary.items) + 1
    db.session.add(
        ItineraryPlace(
            itinerary_id=itinerary.id,
            place_id=place.id,
            visit_order=next_order,
            estimated_duration=max(15, min(duration or 60, 720)),
            notes=notes,
        )
    )
    db.session.commit()
    flash(f"'{place.name}' adicionado ao roteiro!", "success")
    return redirect(url_for("itineraries.detail", itinerary_id=itinerary.id))


@itineraries_bp.route("/<int:itinerary_id>/itens/<int:item_id>/remover", methods=["POST"])
@login_required
def remove_place(itinerary_id, item_id):
    itinerary = db.get_or_404(Itinerary, itinerary_id)
    _check_owner(itinerary)
    item = ItineraryPlace.query.filter_by(id=item_id, itinerary_id=itinerary.id).first_or_404()
    db.session.delete(item)
    db.session.flush()
    for idx, remaining in enumerate(itinerary.items, start=1):
        remaining.visit_order = idx
    db.session.commit()
    flash("Local removido do roteiro.", "info")
    return redirect(url_for("itineraries.detail", itinerary_id=itinerary.id))


@itineraries_bp.route("/<int:itinerary_id>/itens/<int:item_id>/mover/<direction>", methods=["POST"])
@login_required
def move_place(itinerary_id, item_id, direction):
    itinerary = db.get_or_404(Itinerary, itinerary_id)
    _check_owner(itinerary)
    items = list(itinerary.items)
    idx = next((i for i, it in enumerate(items) if it.id == item_id), None)
    if idx is None:
        abort(404)
    if direction == "up" and idx > 0:
        items[idx - 1], items[idx] = items[idx], items[idx - 1]
    elif direction == "down" and idx < len(items) - 1:
        items[idx + 1], items[idx] = items[idx], items[idx + 1]
    for order, it in enumerate(items, start=1):
        it.visit_order = order
    db.session.commit()
    return redirect(url_for("itineraries.detail", itinerary_id=itinerary.id))
