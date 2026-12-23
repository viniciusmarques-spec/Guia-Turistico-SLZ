from datetime import datetime
from flask import Blueprint, render_template, request, current_app, redirect, url_for, flash
from flask_login import login_required, current_user

from app.models import Event, Category
from app.services.notification import notify_user

events_bp = Blueprint("events", __name__)


@events_bp.route("/")
def list_events():
    q = request.args.get("q", "").strip()
    category_id = request.args.get("categoria", type=int)
    only_free = request.args.get("gratuito") == "1"
    date_str = request.args.get("data", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Event.query
    if q:
        pattern = f"%{q}%"
        query = query.filter(Event.title.ilike(pattern) | Event.location.ilike(pattern))
    if category_id:
        query = query.filter_by(category_id=category_id)
    if only_free:
        query = query.filter_by(is_free=True)
    if date_str:
        try:
            target = datetime.strptime(date_str, "%Y-%m-%d")
            query = query.filter(Event.start_date >= target)
        except ValueError:
            pass

    pagination = query.order_by(Event.start_date.asc()).paginate(
        page=page,
        per_page=current_app.config.get("EVENTS_PER_PAGE", 9),
        error_out=False,
    )
    categories = Category.query.order_by(Category.name.asc()).all()
    return render_template(
        "events/list.html",
        events=pagination.items,
        pagination=pagination,
        categories=categories,
        filters={
            "q": q,
            "categoria": category_id,
            "gratuito": only_free,
            "data": date_str,
        },
    )


@events_bp.route("/<int:event_id>")
def detail(event_id):
    from app.extensions import db
    event = db.get_or_404(Event, event_id)
    return render_template("events/detail.html", event=event)


@events_bp.route("/<int:event_id>/lembrete", methods=["POST"])
@login_required
def remind(event_id):
    from app.extensions import db
    event = db.get_or_404(Event, event_id)
    notify_user(
        current_user.id,
        f"Lembrete: {event.title}",
        f"O evento acontecerá em {event.start_date.strftime('%d/%m/%Y às %H:%M')} no local {event.location}.",
        url_for("events.detail", event_id=event.id),
        commit=True,
    )
    flash("Lembrete adicionado às suas notificações!", "success")
    return redirect(url_for("events.detail", event_id=event.id))
