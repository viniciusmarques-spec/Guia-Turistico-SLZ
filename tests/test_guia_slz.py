from datetime import date, datetime, timedelta
from decimal import Decimal
import pytest

from app import create_app
from app.extensions import db
from app.models import (
    Category,
    Place,
    User,
    Review,
    Favorite,
    Itinerary,
    ItineraryPlace,
    Event,
    Partner,
    Service,
    Reservation,
    Payment,
)
from seed import run_seed


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        run_seed()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, email, password):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_v1_public_pages_and_filtering(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "São Luís" in resp.get_data(as_text=True)

    resp_list = client.get("/locais/?q=Palácio")
    assert resp_list.status_code == 200
    assert "Palácio dos Leões" in resp_list.get_data(as_text=True)

    resp_detail = client.get("/locais/1")
    assert resp_detail.status_code == 200
    assert "Informações úteis" in resp_detail.get_data(as_text=True)


def test_v1_admin_crud_requires_admin(client):
    assert client.get("/admin/").status_code == 302
    login(client, "maria@exemplo.com", "turista123")
    assert client.get("/admin/").status_code == 403


def test_v1_admin_can_create_category_and_place(client, app):
    login(client, "admin@guiaslz.com.br", "admin123")
    resp = client.post(
        "/admin/categorias/nova",
        data={"name": "Mirantes", "description": "Vistas da baía", "icon": "bi-binoculars"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        cat = Category.query.filter_by(name="Mirantes").first()
        assert cat is not None
        cat_id = cat.id

    resp_place = client.post(
        "/admin/locais/novo",
        data={
            "name": "Mirante da Torre",
            "category_id": cat_id,
            "description": "Vista panorâmica incrível de São Luís do Maranhão.",
            "address": "Av. Principal, 100",
            "neighborhood": "Centro",
            "region": "Centro Histórico",
            "opening_hours": "8h às 18h",
            "entry_fee": "Gratuito",
        },
        follow_redirects=True,
    )
    assert resp_place.status_code == 200
    with app.app_context():
        assert Place.query.filter_by(name="Mirante da Torre").first() is not None


def test_v2_auth_reviews_and_favorites(client, app):
    resp = client.post(
        "/auth/cadastro",
        data={
            "name": "João Teste",
            "email": "joao@teste.com",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200

    # Avaliar local
    resp_rev = client.post(
        "/avaliacoes/locais/1",
        data={"rating": 5, "comment": "Excelente passeio histórico!"},
        follow_redirects=True,
    )
    assert resp_rev.status_code == 200

    # Favoritar e desfavoritar
    resp_fav = client.post(
        "/favoritos/toggle/1",
        headers={"Accept": "application/json"},
    )
    assert resp_fav.get_json()["favorited"] is True
    resp_unfav = client.post(
        "/favoritos/toggle/1",
        headers={"Accept": "application/json"},
    )
    assert resp_unfav.get_json()["favorited"] is False


def test_v3_itineraries_map_and_events(client, app):
    assert client.get("/mapa").status_code == 200
    api_places = client.get("/api/locais").get_json()
    assert len(api_places) >= 5
    assert client.get("/regioes").status_code == 200
    assert client.get("/eventos/").status_code == 200

    login(client, "maria@exemplo.com", "turista123")
    client.post(
        "/roteiros/novo",
        data={
            "title": "Roteiro Teste Praias",
            "description": "Manhã e tarde na orla.",
            "start_date": (date.today() + timedelta(days=3)).isoformat(),
            "is_public": "y",
        },
        follow_redirects=True,
    )
    with app.app_context():
        it = Itinerary.query.filter_by(title="Roteiro Teste Praias").first()
        assert it is not None
        it_id = it.id
        places = Place.query.limit(2).all()

    client.post(f"/roteiros/{it_id}/adicionar", data={"place_id": places[0].id, "estimated_duration": 60})
    client.post(f"/roteiros/{it_id}/adicionar", data={"place_id": places[1].id, "estimated_duration": 90})
    with app.app_context():
        it = db.session.get(Itinerary, it_id)
        assert it.total_duration_minutes == 150
        second_item_id = it.items[1].id

    client.post(f"/roteiros/{it_id}/itens/{second_item_id}/mover/up")
    with app.app_context():
        it = db.session.get(Itinerary, it_id)
        assert it.items[0].id == second_item_id


def test_v4_assistant_notifications_and_admin_dashboard(client):
    resp = client.post("/api/assistente", json={"question": "O que fazer em São Luís em um dia?"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "São Luís" in data["answer"]

    login(client, "admin@guiaslz.com.br", "admin123")
    dash = client.get("/admin/")
    assert dash.status_code == 200
    assert "Painel Administrativo" in dash.get_data(as_text=True)


def test_v5_marketplace_reservation_payment_and_refund(client, app):
    resp = client.get("/parceiros/")
    assert resp.status_code == 200
    assert "City Tour" in resp.get_data(as_text=True)

    login(client, "maria@exemplo.com", "turista123")
    with app.app_context():
        srv = Service.query.first()
        srv_id = srv.id

    resp_res = client.post(
        f"/reservas/servicos/{srv_id}/reservar",
        data={
            "reservation_date": (date.today() + timedelta(days=10)).isoformat(),
            "participants": 2,
            "notes": "Teste automatizado",
        },
        follow_redirects=False,
    )
    assert resp_res.status_code == 302

    with app.app_context():
        res = Reservation.query.filter_by(notes="Teste automatizado").first()
        assert res is not None
        res_id = res.id

    client.post(f"/reservas/{res_id}/pagamento", data={"payment_method": "pix"}, follow_redirects=True)
    with app.app_context():
        res = db.session.get(Reservation, res_id)
        assert res.status == "confirmed"
        assert res.payment.status == "approved"

    client.post(f"/reservas/{res_id}/cancelar", follow_redirects=True)
    with app.app_context():
        res = db.session.get(Reservation, res_id)
        assert res.status == "cancelled"
        assert res.payment.status == "refunded"
