import math
from typing import Iterable


REGIONS_SLZ = [
    {
        "name": "Centro Histórico",
        "description": "Patrimônio Cultural da Humanidade pela UNESCO, com casarões revestidos de azulejos portugueses, igrejas seculares e museus.",
        "neighborhoods": ["Centro", "Praia Grande", "Desterro", "Madre Deus", "Lira"],
        "color": "#143D6B",
    },
    {
        "name": "Litoral e Praias",
        "description": "Faixa litorânea de grandes marés, orla revitalizada, barracas de frutos do mar e pôr do sol inesquecível.",
        "neighborhoods": ["Ponta d'Areia", "São Marcos", "Calhau", "Olho d'Água", "Ponta do Farol"],
        "color": "#1C7C9C",
    },
    {
        "name": "Zona Moderna e Gastronômica",
        "description": "Região vibrante com restaurantes contemporâneos, praças, parques, shoppings e vida noturna.",
        "neighborhoods": ["Renascença", "Lagoa da Jansen", "Cohama", "Turu", "Beira-Mar"],
        "color": "#C85A32",
    },
    {
        "name": "Arredores e Cultura Popular",
        "description": "Redutos tradicionais de bumba meu boi, tambor de crioula, artesanato e áreas verdes.",
        "neighborhoods": ["João Paulo", "Vinhais", "Raposa", "São José de Ribamar", "Anil"],
        "color": "#B87A1E",
    },
]


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calcula a distância em quilômetros entre duas coordenadas geográficas."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def find_nearby_places(target_place, candidates: Iterable, limit: int = 4, max_km: float = 15.0):
    """Retorna pontos turísticos mais próximos ordenados por distância."""
    if target_place.latitude is None or target_place.longitude is None:
        return []
    scored = []
    for place in candidates:
        if place.id == target_place.id:
            continue
        if place.latitude is None or place.longitude is None:
            continue
        dist = haversine_km(
            target_place.latitude,
            target_place.longitude,
            place.latitude,
            place.longitude,
        )
        if dist <= max_km:
            scored.append((round(dist, 2), place))
    scored.sort(key=lambda item: item[0])
    return scored[:limit]


def geocode_address(address: str) -> tuple[float | None, float | None]:
    """Geocodifica endereço em São Luís via Nominatim (com fallback seguro offline)."""
    if not address:
        return None, None
    try:
        from geopy.geocoders import Nominatim

        geolocator = Nominatim(user_agent="guia-slz-app/1.0", timeout=4)
        query = address if "São Luís" in address else f"{address}, São Luís, Maranhão, Brasil"
        location = geolocator.geocode(query)
        if location:
            return float(location.latitude), float(location.longitude)
    except Exception:
        pass
    return None, None
