from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Category, Place, Event, Service, Notification
from app.services.recommendation import recommend_places_for_user
from app.services.assistant import ask_assistant
from app.services.maps import REGIONS_SLZ

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    categories = Category.query.order_by(Category.name.asc()).all()
    featured_places = Place.query.filter_by(is_featured=True).order_by(Place.created_at.desc()).limit(6).all()
    if not featured_places:
        featured_places = Place.query.order_by(Place.created_at.desc()).limit(6).all()
    recommended = recommend_places_for_user(current_user, limit=4)
    upcoming_events = Event.query.order_by(Event.start_date.asc()).limit(3).all()
    featured_services = Service.query.filter_by(status="active").order_by(Service.created_at.desc()).limit(3).all()

    stats = {
        "places": Place.query.count(),
        "events": Event.query.count(),
        "categories": Category.query.count(),
        "services": Service.query.filter_by(status="active").count(),
    }
    return render_template(
        "main/index.html",
        categories=categories,
        featured_places=featured_places,
        recommended=recommended,
        upcoming_events=upcoming_events,
        featured_services=featured_services,
        stats=stats,
    )


@main_bp.route("/mapa")
def map_view():
    categories = Category.query.order_by(Category.name.asc()).all()
    category_id = request.args.get("categoria", type=int)
    query = Place.query.filter(Place.latitude.isnot(None), Place.longitude.isnot(None))
    if category_id:
        query = query.filter_by(category_id=category_id)
    places = query.all()
    places_json = [p.to_map_dict() for p in places]
    return render_template(
        "main/map.html",
        categories=categories,
        places=places,
        places_json=places_json,
        selected_category=category_id,
    )


@main_bp.route("/api/locais")
def api_places():
    category_id = request.args.get("categoria", type=int)
    region = request.args.get("regiao", "").strip()
    query = Place.query.filter(Place.latitude.isnot(None), Place.longitude.isnot(None))
    if category_id:
        query = query.filter_by(category_id=category_id)
    if region:
        query = query.filter_by(region=region)
    return jsonify([p.to_map_dict() for p in query.all()])


@main_bp.route("/regioes")
def regions():
    enriched = []
    for reg in REGIONS_SLZ:
        reg_places = Place.query.filter_by(region=reg["name"]).all()
        enriched.append({**reg, "places": reg_places, "count": len(reg_places)})
    return render_template("main/regions.html", regions=enriched)


@main_bp.route("/assistente")
def assistant():
    suggestions = [
        "O que fazer em São Luís em um dia?",
        "Quais museus posso visitar?",
        "Quais lugares são interessantes para visitar com crianças?",
        "Onde comer comida típica maranhense?",
        "Quais são os próximos eventos culturais?",
        "Quais passeios posso reservar agora?",
    ]
    return render_template("main/assistant.html", suggestions=suggestions)


@main_bp.route("/api/assistente", methods=["POST"])
def api_assistant():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Digite uma pergunta sobre São Luís."}), 400
    result = ask_assistant(question)
    return jsonify(result)


@main_bp.route("/notificacoes")
@login_required
def notifications():
    items = (
        Notification.query.filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    return render_template("main/notifications.html", notifications=items)


@main_bp.route("/notificacoes/<int:notif_id>/ler", methods=["POST"])
@login_required
def mark_notification_read(notif_id):
    notif = Notification.query.filter_by(id=notif_id, user_id=current_user.id).first_or_404()
    notif.read = True
    db.session.commit()
    if notif.link:
        return redirect(notif.link)
    return redirect(url_for("main.notifications"))


@main_bp.route("/notificacoes/ler-todas", methods=["POST"])
@login_required
def mark_all_notifications_read():
    Notification.query.filter_by(user_id=current_user.id, read=False).update({"read": True})
    db.session.commit()
    flash("Todas as notificações foram marcadas como lidas.", "success")
    return redirect(url_for("main.notifications"))


@main_bp.route("/sobre")
def about():
    return render_template("main/about.html")
