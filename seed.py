"""Seed realista de São Luís do Maranhão (V1 a V5) + gerador de banners SVG locais."""

import os
from datetime import datetime, timedelta, date
from pathlib import Path
from decimal import Decimal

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
    Notification,
    UserPreference,
    PlaceView,
    Partner,
    Service,
    Reservation,
    Payment,
    PartnerReview,
)
from app.services.uploads import slugify


SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" width="800" height="500">
  <defs>
    <pattern id="azulejo" width="64" height="64" patternUnits="userSpaceOnUse">
      <rect width="64" height="64" fill="none" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
      <path d="M32 8 L56 32 L32 56 L8 32 Z" fill="none" stroke="rgba(255,255,255,0.14)" stroke-width="1.5"/>
      <circle cx="32" cy="32" r="5" fill="rgba(255,255,255,0.14)"/>
    </pattern>
  </defs>
  <rect width="800" height="500" fill="{c1}"/>
  <rect width="800" height="500" fill="url(#azulejo)"/>
  <rect x="0" y="340" width="800" height="160" fill="{c2}"/>
  <circle cx="660" cy="130" r="68" fill="{c2}"/>
  <rect x="44" y="294" rx="8" ry="8" width="190" height="30" fill="#FFFFFF"/>
  <text x="58" y="314" font-family="DM Sans, Arial, sans-serif" font-size="13" font-weight="700" fill="#1A202C">{tag}</text>
  <text x="44" y="398" font-family="Plus Jakarta Sans, Arial, sans-serif" font-size="34" font-weight="800" fill="#FFFFFF">{title}</text>
  <text x="44" y="438" font-family="DM Sans, Arial, sans-serif" font-size="18" font-weight="500" fill="rgba(255,255,255,0.9)">{subtitle}</text>
</svg>
"""


def _write_svg(out_dir: Path, filename: str, title: str, subtitle: str, tag: str, c1: str, c2: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    content = SVG_TEMPLATE.format(
        title=title.replace("&", "&amp;"),
        subtitle=subtitle.replace("&", "&amp;"),
        tag=tag.replace("&", "&amp;"),
        c1=c1,
        c2=c2,
    )
    (out_dir / filename).write_text(content, encoding="utf-8")


def generate_seed_images():
    img_dir = Path(__file__).resolve().parent / "app" / "static" / "img" / "places"
    assets = [
        ("placeholder.svg", "São Luís - MA", "Patrimônio Cultural da Humanidade", "Guia SLZ", "#0e2c4e", "#1c7c9c"),
        ("evento-padrao.svg", "Cultura Maranhense", "Agenda oficial de eventos em São Luís", "Evento", "#7c2d12", "#c85a32"),
        ("passeio-padrao.svg", "Experiências Locais", "Passeios e tours guiados na Ilha", "Marketplace", "#143d6b", "#b87a1e"),
        ("palacio-leoes.svg", "Palácio dos Leões", "Av. Dom Pedro II • Centro Histórico", "Centro Histórico", "#0e2c4e", "#1e5b99"),
        ("rua-portugal.svg", "Rua Portugal", "Azulejos históricos • Praia Grande", "Centro Histórico", "#143d6b", "#c85a32"),
        ("igreja-se.svg", "Catedral da Sé", "Igreja de N. Sra. da Vitória • Centro", "Igrejas", "#1e3a5f", "#8a5a10"),
        ("praia-calhau.svg", "Praia do Calhau", "Orla ampla, marés e brisa do Atlântico", "Praias", "#0b5c7a", "#2ca6a4"),
        ("ponta-areia.svg", "Ponta d'Areia", "Espigão Costeiro e pôr do sol", "Praias", "#0f4c75", "#e8a838"),
        ("olho-dagua.svg", "Olho d'Água", "Falésias, dunas e restaurantes à beira-mar", "Praias", "#134e5e", "#71b280"),
        ("museu-historico.svg", "Museu Histórico", "Acervo artístico e colonial maranhense", "Museus", "#2c2255", "#6a3d7a"),
        ("casa-tambor.svg", "Casa do Tambor", "Memória viva do Tambor de Crioula", "Cultura e Lazer", "#8c2d19", "#e8a838"),
        ("teatro-arthur.svg", "Teatro Arthur Azevedo", "Segundo teatro mais antigo do Brasil", "Cultura e Lazer", "#5c1a1b", "#a84826"),
        ("lagoa-jansen.svg", "Lagoa da Jansen", "Caminhada, gastronomia e vista noturna", "Parques e Praças", "#114b5f", "#1a936f"),
        ("parque-rangedor.svg", "Parque do Rangedor", "Trilhas, lazer e natureza em família", "Parques e Praças", "#1b4332", "#40916c"),
        ("gastronomia-slz.svg", "Sabores do Maranhão", "Arroz de cuxá, peixe pedra e Guaraná Jesus", "Gastronomia", "#9a3412", "#d97706"),
        ("sao-joao.svg", "São João do Maranhão", "Bumba meu boi e arraiais tradicionais", "Festas Juninas", "#7f1d1d", "#ca8a04"),
        ("raposa-tour.svg", "Fronhas Maranhenses", "Passeio de barco pelos igarapés de Raposa", "Passeio", "#0c4a6e", "#0891b2"),
    ]
    for args in assets:
        _write_svg(img_dir, *args)


def run_seed():
    generate_seed_images()
    db.create_all()

    # 1. Categorias (V1)
    categories_data = [
        ("Praias", "Orla, banhos de mar e pôr do sol sobre o Atlântico.", "bi-umbrella-fill"),
        ("Centro Histórico", "Casarões coloniais, ladeiras de pedra e azulejos portugueses.", "bi-buildings-fill"),
        ("Museus", "Acervos históricos, artísticos e da cultura popular maranhense.", "bi-bank2"),
        ("Igrejas", "Templos centenários com arte sacra e arquitetura colonial.", "bi-house-heart-fill"),
        ("Parques e Praças", "Áreas verdes, lagoas, trilhas e espaços para toda a família.", "bi-tree-fill"),
        ("Gastronomia", "Restaurantes típicos com arroz de cuxá, frutos do mar e juçara.", "bi-cup-hot-fill"),
        ("Cultura e Lazer", "Teatros, feiras de artesanato, bumba meu boi e tambor de crioula.", "bi-music-note-beamed"),
    ]
    cat_map = {}
    for name, desc, icon in categories_data:
        cat = Category.query.filter_by(name=name).first()
        if not cat:
            cat = Category(name=name, slug=slugify(name), description=desc, icon=icon)
            db.session.add(cat)
            db.session.flush()
        cat_map[name] = cat

    # 2. Usuários iniciais (V2–V5)
    admin_email = os.getenv("ADMIN_EMAIL", "admin@guiaslz.com.br")
    admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
    admin = User.query.filter_by(email=admin_email).first()
    if not admin:
        admin = User(name="Admin Guia SLZ", email=admin_email, role="admin", city="São Luís - MA")
        admin.set_password(admin_password)
        db.session.add(admin)

    tourist = User.query.filter_by(email="maria@exemplo.com").first()
    if not tourist:
        tourist = User(
            name="Maria Silva",
            email="maria@exemplo.com",
            role="tourist",
            city="Fortaleza - CE",
            bio="Apaixonada por cultura nordestina, história e gastronomia regional.",
        )
        tourist.set_password("turista123")
        db.session.add(tourist)

    partner_user = User.query.filter_by(email="parceiro@ilhatour.com.br").first()
    if not partner_user:
        partner_user = User(
            name="Carlos Mendes",
            email="parceiro@ilhatour.com.br",
            role="partner",
            city="São Luís - MA",
            bio="Guia credenciado Cadastur com 12 anos de experiência na Ilha do Amor.",
        )
        partner_user.set_password("parceiro123")
        db.session.add(partner_user)
    db.session.flush()

    # 3. Pontos Turísticos reais de São Luís (V1 + V2 + V3)
    places_data = [
        {
            "name": "Palácio dos Leões",
            "category": "Centro Histórico",
            "description": "Sede do Governo do Maranhão e um dos maiores símbolos arquitetônicos de São Luís. Construído originalmente no século XVII, abriga salões nobres, obras de arte, tapetes persas e vista privilegiada para a Baía de São Marcos.",
            "address": "Av. Dom Pedro II, s/n",
            "neighborhood": "Centro",
            "region": "Centro Histórico",
            "opening_hours": "Terça a domingo, das 9h às 17h",
            "entry_fee": "Gratuito (visita guiada)",
            "phone": "(98) 3218-9900",
            "instagram": "@palaciodosleoesma",
            "accessibility": "Rampas de acesso e elevador interno",
            "latitude": -2.5284,
            "longitude": -44.3069,
            "image": "/static/img/places/palacio-leoes.svg",
            "is_featured": True,
        },
        {
            "name": "Rua Portugal e Beco Catarina Mina",
            "category": "Centro Histórico",
            "description": "Coração do projeto Reviver, a Rua Portugal encanta pelas fachadas preservadas revestidas de azulejos portugueses do século XIX, lojas de artesanato, cafés, livrarias e galerias culturais.",
            "address": "Rua Portugal, Praia Grande",
            "neighborhood": "Praia Grande",
            "region": "Centro Histórico",
            "opening_hours": "Aberto 24 horas (comércio das 9h às 18h)",
            "entry_fee": "Gratuito",
            "accessibility": "Piso de paralelepípedo irregular",
            "latitude": -2.5299,
            "longitude": -44.3046,
            "image": "/static/img/places/rua-portugal.svg",
            "is_featured": True,
        },
        {
            "name": "Igreja da Sé (Catedral Nossa Senhora da Vitória)",
            "category": "Igrejas",
            "description": "Principal templo católico do Maranhão, localizado na Praça Pedro II. Seu altar-mor dourado em estilo barroco impressiona visitantes pela riqueza de detalhes e importância histórica.",
            "address": "Av. Dom Pedro II, s/n",
            "neighborhood": "Centro",
            "region": "Centro Histórico",
            "opening_hours": "Segunda a domingo, das 7h às 18h",
            "entry_fee": "Gratuito",
            "accessibility": "Acesso lateral com rampa",
            "latitude": -2.5289,
            "longitude": -44.3044,
            "image": "/static/img/places/igreja-se.svg",
            "is_featured": False,
        },
        {
            "name": "Praia do Calhau",
            "category": "Praias",
            "description": "Uma das praias urbanas mais movimentadas e extensas de São Luís, famosa pela larga faixa de areia durante a maré baixa, calçadão para caminhadas e bares servindo frutos do mar frescos.",
            "address": "Av. Litorânea, s/n",
            "neighborhood": "Calhau",
            "region": "Litoral e Praias",
            "opening_hours": "Acesso livre",
            "entry_fee": "Gratuito",
            "accessibility": "Calçadão nivelado e rampas em alguns pontos",
            "latitude": -2.4828,
            "longitude": -44.2591,
            "image": "/static/img/places/praia-calhau.svg",
            "is_featured": True,
        },
        {
            "name": "Espigão Costeiro da Ponta d'Areia",
            "category": "Praias",
            "description": "Um dos melhores pontos da cidade para contemplar o pôr do sol. O píer avança sobre o mar conectando a Ponta d'Areia à vista panorâmica do Centro Histórico e da Baía de São Marcos.",
            "address": "Av. Nina Rodrigues, Ponta d'Areia",
            "neighborhood": "Ponta d'Areia",
            "region": "Litoral e Praias",
            "opening_hours": "Acesso livre todos os dias",
            "entry_fee": "Gratuito",
            "accessibility": "Passarela totalmente acessível",
            "latitude": -2.5015,
            "longitude": -44.3168,
            "image": "/static/img/places/ponta-areia.svg",
            "is_featured": True,
        },
        {
            "name": "Praia do Olho d'Água",
            "category": "Praias",
            "description": "Praia tranquila cercada por dunas, falésias suaves e ventos ideais para kitesurf. Excelente escolha para quem busca um ambiente mais reservado e bons quiosques familiares.",
            "address": "Av. Litorânea, Olho d'Água",
            "neighborhood": "Olho d'Água",
            "region": "Litoral e Praias",
            "opening_hours": "Acesso livre",
            "entry_fee": "Gratuito",
            "latitude": -2.4785,
            "longitude": -44.2349,
            "image": "/static/img/places/olho-dagua.svg",
            "is_featured": False,
        },
        {
            "name": "Museu Histórico e Artístico do Maranhão",
            "category": "Museus",
            "description": "Instalado em um solar senhorial do século XIX, o museu reconstrói o cotidiano da aristocracia ludovicense com mobiliário de época, porcelanas, pratarias, esculturas e telas de artistas maranhenses.",
            "address": "Rua do Sol, 302",
            "neighborhood": "Centro",
            "region": "Centro Histórico",
            "opening_hours": "Terça a domingo, das 9h às 17h",
            "entry_fee": "R$ 5,00 (meia para estudantes)",
            "phone": "(98) 3218-9920",
            "accessibility": "Piso térreo acessível",
            "latitude": -2.5315,
            "longitude": -44.2998,
            "image": "/static/img/places/museu-historico.svg",
            "is_featured": False,
        },
        {
            "name": "Casa do Tambor de Crioula",
            "category": "Cultura e Lazer",
            "description": "Centro de memória dedicado ao Tambor de Crioula, manifestação afro-brasileira reconhecida como Patrimônio Cultural Imaterial do Brasil, com exposições, oficinas e rodas culturais.",
            "address": "Rua da Estrela, 142",
            "neighborhood": "Praia Grande",
            "region": "Centro Histórico",
            "opening_hours": "Terça a domingo, das 9h às 18h",
            "entry_fee": "Gratuito",
            "accessibility": "Elevador de acesso",
            "latitude": -2.5319,
            "longitude": -44.3033,
            "image": "/static/img/places/casa-tambor.svg",
            "is_featured": True,
        },
        {
            "name": "Teatro Arthur Azevedo",
            "category": "Cultura e Lazer",
            "description": "Inaugurado em 1817, é o segundo teatro mais antigo do Brasil em funcionamento. Sua arquitetura neoclássica e programação variada de peças, concertos e dança são paradas obrigatórias.",
            "address": "Rua do Sol, 180",
            "neighborhood": "Centro",
            "region": "Centro Histórico",
            "opening_hours": "Visitas guiadas de terça a sábado, 14h às 17h",
            "entry_fee": "Conforme programação",
            "latitude": -2.5306,
            "longitude": -44.2991,
            "image": "/static/img/places/teatro-arthur.svg",
            "is_featured": False,
        },
        {
            "name": "Parque Estadual da Lagoa da Jansen",
            "category": "Parques e Praças",
            "description": "Cartão-postal da zona moderna, reúne pista de cooper, ciclovia, quadras esportivas, espaço infantil e uma das áreas gastronômicas mais animadas de São Luís.",
            "address": "Av. Ana Jansen, s/n",
            "neighborhood": "Lagoa da Jansen",
            "region": "Zona Moderna e Gastronômica",
            "opening_hours": "Aberto todos os dias",
            "entry_fee": "Gratuito",
            "accessibility": "Calçadão plano e acessível",
            "latitude": -2.5011,
            "longitude": -44.3016,
            "image": "/static/img/places/lagoa-jansen.svg",
            "is_featured": False,
        },
        {
            "name": "Parque Estadual do Rangedor",
            "category": "Parques e Praças",
            "description": "Pulmão verde no coração urbano, com trilhas ecológicas, parquinhos infantis, bicicletário, espaço pet e área de convivência cercada por vegetação nativa.",
            "address": "Av. Deputado Luís Eduardo Magalhães, s/n",
            "neighborhood": "Cohama",
            "region": "Zona Moderna e Gastronômica",
            "opening_hours": "Todos os dias, das 5h às 21h",
            "entry_fee": "Gratuito",
            "accessibility": "Trilhas principais pavimentadas",
            "latitude": -2.5071,
            "longitude": -44.2624,
            "image": "/static/img/places/parque-rangedor.svg",
            "is_featured": False,
        },
        {
            "name": "Cozinha Tradicional da Praia Grande",
            "category": "Gastronomia",
            "description": "Polo gastronômico histórico onde restaurantes servem os grandes clássicos do Maranhão: arroz de cuxá, torta de camarão, caldeirada, peixe pedra frito e Guaraná Jesus bem gelado.",
            "address": "Rua da Estrela, s/n",
            "neighborhood": "Praia Grande",
            "region": "Centro Histórico",
            "opening_hours": "Todos os dias, das 11h30 às 23h",
            "entry_fee": "A la carte",
            "instagram": "@saboresdasma",
            "latitude": -2.5311,
            "longitude": -44.3041,
            "image": "/static/img/places/gastronomia-slz.svg",
            "is_featured": True,
        },
    ]

    place_map = {}
    for data in places_data:
        existing = Place.query.filter_by(name=data["name"]).first()
        if not existing:
            existing = Place(
                name=data["name"],
                category_id=cat_map[data["category"]].id,
                description=data["description"],
                address=data["address"],
                neighborhood=data["neighborhood"],
                region=data["region"],
                opening_hours=data["opening_hours"],
                entry_fee=data.get("entry_fee", "Gratuito"),
                phone=data.get("phone", ""),
                instagram=data.get("instagram", ""),
                accessibility=data.get("accessibility", ""),
                latitude=data["latitude"],
                longitude=data["longitude"],
                image=data["image"],
                is_featured=data["is_featured"],
            )
            db.session.add(existing)
            db.session.flush()
        place_map[data["name"]] = existing

    # 4. Avaliações, Favoritos, Preferências e Views (V2 + V4)
    sample_reviews = [
        ("Palácio dos Leões", 5, "Visita guiada impecável! A vista da baía e a história do lugar são emocionantes."),
        ("Rua Portugal e Beco Catarina Mina", 5, "Cada fachada conta uma história. Ótimo lugar para fotos e comprar artesanato."),
        ("Espigão Costeiro da Ponta d'Areia", 5, "O pôr do sol mais bonito que já vi no Brasil! Clima agradável e seguro."),
        ("Praia do Calhau", 4, "Faixa de areia imensa e ótimas barracas de peixe frito. Vale ir na maré baixa."),
        ("Casa do Tambor de Crioula", 5, "Energia incrível! Aprendemos muito sobre a cultura maranhense."),
        ("Cozinha Tradicional da Praia Grande", 5, "Arroz de cuxá e torta de camarão inesquecíveis. Recomendo demais!"),
    ]
    for pname, rating, comment in sample_reviews:
        pl = place_map.get(pname)
        if pl and not Review.query.filter_by(user_id=tourist.id, place_id=pl.id).first():
            db.session.add(Review(user_id=tourist.id, place_id=pl.id, rating=rating, comment=comment, status="approved"))

    for pname in ["Palácio dos Leões", "Espigão Costeiro da Ponta d'Areia"]:
        pl = place_map.get(pname)
        if pl and not Favorite.query.filter_by(user_id=tourist.id, place_id=pl.id).first():
            db.session.add(Favorite(user_id=tourist.id, place_id=pl.id))

    for cname, level in [("Centro Histórico", 5), ("Praias", 4), ("Gastronomia", 5), ("Cultura e Lazer", 5)]:
        cat = cat_map.get(cname)
        if cat and not UserPreference.query.filter_by(user_id=tourist.id, category_id=cat.id).first():
            db.session.add(UserPreference(user_id=tourist.id, category_id=cat.id, preference_level=level))

    if PlaceView.query.count() == 0:
        for idx, pl in enumerate(place_map.values()):
            for _ in range(max(2, 8 - idx % 5)):
                db.session.add(PlaceView(user_id=tourist.id, place_id=pl.id))

    # 5. Roteiro de exemplo (V3)
    if not Itinerary.query.filter_by(title="Um dia clássico no Centro Histórico").first():
        it = Itinerary(
            user_id=tourist.id,
            title="Um dia clássico no Centro Histórico",
            description="Roteiro a pé pelos principais casarões de azulejos, museus, igrejas e gastronomia maranhense.",
            start_date=date.today() + timedelta(days=7),
            is_public=True,
        )
        db.session.add(it)
        db.session.flush()
        stops = [
            ("Palácio dos Leões", 60, "Começar às 9h pela visita guiada."),
            ("Igreja da Sé (Catedral Nossa Senhora da Vitória)", 40, "Fica bem ao lado do palácio."),
            ("Rua Portugal e Beco Catarina Mina", 90, "Fotos, azulejos e lojinhas de artesanato."),
            ("Cozinha Tradicional da Praia Grande", 90, "Almoço com arroz de cuxá e Guaraná Jesus."),
            ("Casa do Tambor de Crioula", 60, "Fechar a tarde conhecendo a cultura popular."),
        ]
        for order, (pname, dur, note) in enumerate(stops, start=1):
            db.session.add(
                ItineraryPlace(
                    itinerary_id=it.id,
                    place_id=place_map[pname].id,
                    visit_order=order,
                    estimated_duration=dur,
                    notes=note,
                )
            )

    # 6. Eventos culturais (V3)
    events_data = [
        (
            "Noite de Bumba Meu Boi na Praia Grande",
            "Apresentação tradicional de sotaques de matraca e orquestra celebrando o folclore maranhense com barracas de comidas típicas.",
            "Praça Nauro Machado, Praia Grande",
            "Praia Grande",
            datetime.now() + timedelta(days=5, hours=19),
            True,
            0,
            "/static/img/places/sao-joao.svg",
            "Cultura e Lazer",
        ),
        (
            "Feirinha São Luís na Praça Benedito Leite",
            "Edição especial reunindo artesanato regional, quitandas, música ao vivo e atrações infantis ao ar livre.",
            "Praça Benedito Leite, Centro",
            "Centro",
            datetime.now() + timedelta(days=10, hours=9),
            True,
            0,
            "/static/img/places/rua-portugal.svg",
            "Cultura e Lazer",
        ),
        (
            "Festival de Sabores da Ilha",
            "Degustações, oficinas culinárias com chefs locais e shows ao pôr do sol na orla da Lagoa da Jansen.",
            "Parque da Lagoa da Jansen",
            "Lagoa da Jansen",
            datetime.now() + timedelta(days=18, hours=16),
            False,
            35,
            "/static/img/places/gastronomia-slz.svg",
            "Gastronomia",
        ),
    ]
    for title, desc, loc, nb, dt, is_free, price, img, cat_name in events_data:
        if not Event.query.filter_by(title=title).first():
            db.session.add(
                Event(
                    title=title,
                    description=desc,
                    location=loc,
                    neighborhood=nb,
                    start_date=dt,
                    is_free=is_free,
                    price=Decimal(price),
                    image=img,
                    category_id=cat_map[cat_name].id,
                )
            )

    # 7. Parceiro e Serviços Marketplace (V5)
    partner = Partner.query.filter_by(user_id=partner_user.id).first()
    if not partner:
        partner = Partner(
            user_id=partner_user.id,
            business_name="Ilha Tour São Luís",
            business_type="agencia",
            description="Agência especializada em city tours históricos, passeios de barco em Raposa e experiências culturais em São Luís.",
            document_number="12.345.678/0001-90",
            phone="(98) 99999-0101",
            email="contato@ilhatour.com.br",
            website="https://ilhatour.example.com",
            status="approved",
        )
        db.session.add(partner)
        db.session.flush()

    services_data = [
        (
            "City Tour Histórico com Guia Credenciado",
            "Caminhada guiada de 4 horas pelo Centro Histórico (UNESCO), visitando Palácio dos Leões, Rua Portugal, Catedral da Sé e Museu Histórico.",
            "City Tour",
            Decimal("110.00"),
            15,
            "Ter a Dom, 09h e 14h",
            "4 horas",
            "Praça Pedro II (em frente ao Palácio dos Leões)",
            "/static/img/places/palacio-leoes.svg",
        ),
        (
            "Passeio de Barco nas Fronhas Maranhenses (Raposa)",
            "Navegação pelos igarapés e manguezais da cidade vizinha de Raposa, parada para banho nas dunas brancas e visita às rendeiras de bilro.",
            "Passeio",
            Decimal("185.00"),
            12,
            "Qui a Dom, 08h30",
            "6 horas",
            "Embarque no Cais da Raposa ou traslado incluso",
            "/static/img/places/raposa-tour.svg",
        ),
        (
            "Rota Gastronômica & Pôr do Sol no Espigão",
            "Experiência noturna pelos sabores típicos maranhenses com degustação guiada e parada especial para o entardecer na Ponta d'Areia.",
            "Gastronomia",
            Decimal("145.00"),
            10,
            "Sex e Sáb, 16h30",
            "3h30",
            "Espigão Costeiro da Ponta d'Areia",
            "/static/img/places/ponta-areia.svg",
        ),
    ]
    service_list = []
    for title, desc, stype, price, max_p, days, dur, meet, img in services_data:
        srv = Service.query.filter_by(title=title).first()
        if not srv:
            srv = Service(
                partner_id=partner.id,
                title=title,
                description=desc,
                service_type=stype,
                price=price,
                max_participants=max_p,
                available_days=days,
                duration=dur,
                meeting_point=meet,
                image=img,
                status="active",
            )
            db.session.add(srv)
            db.session.flush()
        service_list.append(srv)

    if service_list and not Reservation.query.filter_by(user_id=tourist.id).first():
        res = Reservation(
            user_id=tourist.id,
            service_id=service_list[0].id,
            reservation_date=date.today() + timedelta(days=14),
            participants=2,
            total_price=service_list[0].price * 2,
            status="confirmed",
            notes="Preferência pelo turno da manhã.",
        )
        db.session.add(res)
        db.session.flush()
        db.session.add(
            Payment(
                reservation_id=res.id,
                amount=res.total_price,
                payment_method="pix",
                transaction_id="SLZ-DEMO0001PIX",
                status="approved",
            )
        )
        db.session.add(
            PartnerReview(
                user_id=tourist.id,
                service_id=service_list[0].id,
                rating=5,
                comment="Guia muito atencioso e cheio de histórias fascinantes sobre São Luís!",
                partner_reply="Muito obrigado pela visita, Maria! Volte sempre à Ilha do Amor.",
                replied_at=datetime.now(),
            )
        )

    # 8. Notificação de boas-vindas (V4)
    if not Notification.query.filter_by(user_id=tourist.id).first():
        db.session.add(
            Notification(
                user_id=tourist.id,
                title="Bem-vinda ao Guia SLZ!",
                message="Suas recomendações personalizadas já estão prontas na página inicial. Confira também os próximos eventos culturais!",
                link="/",
                read=False,
            )
        )

    db.session.commit()
    print("✅ Seed do Guia SLZ concluído com sucesso!")
    print(f"   Admin:    {admin_email} / {admin_password}")
    print("   Turista:  maria@exemplo.com / turista123")
    print("   Parceiro: parceiro@ilhatour.com.br / parceiro123")


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        run_seed()
