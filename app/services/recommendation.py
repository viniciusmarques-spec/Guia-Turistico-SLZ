from collections import Counter
from sqlalchemy import func

from app.extensions import db
from app.models import Place, Favorite, Review, UserPreference, PlaceView


def recommend_places_for_user(user, limit: int = 6) -> list[Place]:
    """Motor de recomendação (V4) baseado em preferências, favoritos, avaliações e visualizações."""
    all_places = Place.query.all()
    if not all_places:
        return []

    # Visitante não autenticado: recomenda destaques mais bem avaliados e populares
    if not user or not getattr(user, "is_authenticated", False):
        return sorted(
            all_places,
            key=lambda p: (p.is_featured, p.average_rating, p.review_count, p.view_count),
            reverse=True,
        )[:limit]

    category_weights = Counter()

    # 1. Preferências explícitas do usuário (peso alto)
    for pref in UserPreference.query.filter_by(user_id=user.id).all():
        category_weights[pref.category_id] += pref.preference_level * 3.0

    # 2. Favoritos (peso alto)
    favorite_ids = set()
    for fav in Favorite.query.filter_by(user_id=user.id).all():
        favorite_ids.add(fav.place_id)
        if fav.place:
            category_weights[fav.place.category_id] += 5.0

    # 3. Avaliações anteriores (positivas reforçam a categoria)
    reviewed_ids = set()
    for rev in Review.query.filter_by(user_id=user.id).all():
        reviewed_ids.add(rev.place_id)
        if rev.place:
            if rev.rating >= 4:
                category_weights[rev.place.category_id] += 4.0
            elif rev.rating <= 2:
                category_weights[rev.place.category_id] -= 2.0

    # 4. Histórico de visualizações
    viewed_counts = (
        db.session.query(Place.category_id, func.count(PlaceView.id))
        .join(PlaceView, PlaceView.place_id == Place.id)
        .filter(PlaceView.user_id == user.id)
        .group_by(Place.category_id)
        .all()
    )
    for cat_id, count in viewed_counts:
        category_weights[cat_id] += min(count * 1.2, 6.0)

    def score_place(place: Place) -> float:
        score = category_weights.get(place.category_id, 0.0)
        score += place.average_rating * 1.5
        score += min(place.review_count * 0.4, 3.0)
        if place.is_featured:
            score += 1.5
        # Prioriza descobertas novas (penaliza levemente já favoritados/avaliados)
        if place.id in favorite_ids:
            score -= 6.0
        if place.id in reviewed_ids:
            score -= 4.0
        return score

    ranked = sorted(all_places, key=score_place, reverse=True)
    return ranked[:limit]
