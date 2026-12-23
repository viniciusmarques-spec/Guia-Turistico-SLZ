import re
import requests
from flask import current_app

from app.models import Place, Event, Category, Service


def _build_local_context() -> str:
    places = Place.query.limit(20).all()
    events = Event.query.order_by(Event.start_date.asc()).limit(10).all()
    services = Service.query.filter_by(status="active").limit(10).all()
    lines = ["Pontos turísticos de São Luís do Maranhão:"]
    for p in places:
        cat = p.category.name if p.category else "Geral"
        lines.append(f"- {p.name} ({cat}, {p.neighborhood}): {p.description[:140]}")
    if events:
        lines.append("\nPróximos eventos:")
        for e in events:
            lines.append(f"- {e.title} em {e.location} ({e.start_date.strftime('%d/%m/%Y')}) - {e.price_label}")
    if services:
        lines.append("\nPasseios e experiências reserváveis:")
        for s in services:
            lines.append(f"- {s.title} ({s.price_label}, {s.duration})")
    return "\n".join(lines)


def _try_openai(question: str) -> str | None:
    api_key = current_app.config.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    model = current_app.config.get("OPENAI_MODEL", "gpt-4o-mini")
    context = _build_local_context()
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Você é o Assistente Oficial do Guia SLZ, especialista em turismo em São Luís do Maranhão. "
                            "Responda em português brasileiro, de forma acolhedora e objetiva, priorizando os dados abaixo.\n\n"
                            f"{context}"
                        ),
                    },
                    {"role": "user", "content": question},
                ],
                "temperature": 0.6,
                "max_tokens": 500,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None
    return None


def _local_assistant_reply(question: str) -> dict:
    """Motor local inteligente baseado nos dados reais do banco (funciona offline)."""
    q = (question or "").lower().strip()
    suggested_places = []

    def pick_by_category(keywords, limit=4):
        cats = [
            c.id for c in Category.query.all()
            if any(k in c.name.lower() or k in (c.slug or "") for k in keywords)
        ]
        if not cats:
            return []
        return Place.query.filter(Place.category_id.in_(cats)).limit(limit).all()

    if any(w in q for w in ["um dia", "1 dia", "roteiro", "itinerário", "itinerario"]):
        places = Place.query.all()
        historic = [p for p in places if p.region == "Centro Histórico"][:3]
        beaches = [p for p in places if p.category and "praia" in p.category.name.lower()][:1]
        food = [p for p in places if p.category and "gastronomia" in p.category.name.lower()][:1]
        suggested_places = historic + food + beaches
        answer = (
            "Aqui está um roteiro sugerido para curtir **1 dia em São Luís**:\n\n"
            "• **Manhã:** Caminhe pelo Centro Histórico visitando o Palácio dos Leões, a Igreja da Sé e os casarões de azulejos da Praia Grande.\n"
            "• **Almoço:** Experimente um prato típico maranhense (como peixe frito, arroz de cuxá e torta de camarão) na Praia Grande ou Lagoa da Jansen.\n"
            "• **Tarde:** Conheça um museu local (como o Museu Histórico e Artístico) e siga para a orla da Ponta d'Areia ou Espigão Costeiro.\n"
            "• **Pôr do sol e noite:** Aproveite o visual no Espigão Costeiro e encerre com gastronomia e música no Centro Histórico ou Renascença.\n\n"
            "Você pode transformar essa lista em um roteiro editável na aba **Roteiros**!"
        )
    elif any(w in q for w in ["museu", "história", "historia", "patrimônio", "patrimonio", "centro"]):
        suggested_places = pick_by_category(["museu", "centro"], limit=5)
        names = ", ".join(p.name for p in suggested_places) or "Centro Histórico"
        answer = (
            f"São Luís tem um dos conjuntos arquitetônicos mais ricos do Brasil! "
            f"Para explorar história e museus, recomendo começar por: **{names}**.\n\n"
            "Dica: prefira caminhar pelo Centro Histórico pela manhã ou no fim da tarde e use calçados confortáveis para as ladeiras de pedra."
        )
    elif any(w in q for w in ["praia", "mar", "banho", "pôr do sol", "por do sol", "orla"]):
        suggested_places = pick_by_category(["praia"], limit=4)
        names = ", ".join(p.name for p in suggested_places) or "Praia do Calhau e Ponta d'Areia"
        answer = (
            f"As praias mais queridas de São Luís incluem: **{names}**.\n\n"
            "Dica importante: fique atento à variação das marés — o Maranhão tem uma das maiores amplitudes de maré do país!"
        )
    elif any(w in q for w in ["comer", "restaurante", "gastronomia", "comida", "cuxá", "cuxa", "guaraná"]):
        suggested_places = pick_by_category(["gastronomia"], limit=4)
        names = ", ".join(p.name for p in suggested_places) or "restaurantes da Praia Grande e Lagoa da Jansen"
        answer = (
            f"A culinária maranhense é imperdível! Não deixe de provar **arroz de cuxá**, **torta de camarão**, **peixe pedra**, "
            f"**juçara com farinha** e o tradicional **Guaraná Jesus**.\n\nLugares recomendados: **{names}**."
        )
    elif any(w in q for w in ["criança", "crianca", "família", "familia", "parque", "praça", "praca"]):
        suggested_places = pick_by_category(["parque", "praia", "museu"], limit=4)
        names = ", ".join(p.name for p in suggested_places)
        answer = (
            f"Para passear com crianças e família em São Luís, espaços ao ar livre e educativos são ótimas escolhas: "
            f"**{names}**.\n\nO Espigão Costeiro, o Parque do Rangedor e a Lagoa da Jansen costumam ter ótimo movimento no fim da tarde."
        )
    elif any(w in q for w in ["evento", "boi", "junina", "festa", "show", "cultura", "são joão"]):
        events = Event.query.order_by(Event.start_date.asc()).limit(4).all()
        suggested_places = pick_by_category(["cultura", "centro"], limit=3)
        if events:
            items = "\n".join(
                f"• **{e.title}** — {e.start_date.strftime('%d/%m/%Y às %H:%M')} ({e.location}, {e.price_label})"
                for e in events
            )
            answer = f"Confira os próximos eventos culturais em São Luís:\n\n{items}\n\nVeja todos os detalhes na página **Eventos**!"
        else:
            answer = "São Luís respira cultura popular o ano todo — especialmente o bumba meu boi, tambor de crioula e festas juninas no Centro Histórico e no Ceprama."
    elif any(w in q for w in ["passeio", "reserva", "barco", "tour", "guia", "parceiro", "raposa"]):
        services = Service.query.filter_by(status="active").limit(4).all()
        if services:
            items = "\n".join(f"• **{s.title}** — {s.price_label} ({s.duration})" for s in services)
            answer = f"No **Marketplace do Guia SLZ** você pode reservar experiências com parceiros locais:\n\n{items}\n\nAcesse a aba **Passeios** para escolher datas e reservar!"
        else:
            answer = "Em breve teremos novos passeios e experiências guiadas disponíveis para reserva direta no Marketplace."
    elif any(w in q for w in ["igreja", "arquitetura", "religioso"]):
        suggested_places = pick_by_category(["igreja", "centro"], limit=4)
        names = ", ".join(p.name for p in suggested_places)
        answer = f"Entre as igrejas históricas mais marcantes de São Luís estão: **{names}**."
    else:
        tokens = [t for t in re.findall(r"\w+", q) if len(t) >= 4]
        matches = []
        if tokens:
            for p in Place.query.all():
                blob = f"{p.name} {p.description} {p.neighborhood} {p.region}".lower()
                if any(t in blob for t in tokens):
                    matches.append(p)
        if matches:
            suggested_places = matches[:4]
            names = ", ".join(p.name for p in suggested_places)
            answer = f"Encontrei estes pontos em São Luís relacionados à sua busca: **{names}**.\n\nQuer dicas de roteiro, praias, gastronomia ou eventos?"
        else:
            suggested_places = Place.query.filter_by(is_featured=True).limit(4).all()
            answer = (
                "Olá! Sou o **Assistente Guia SLZ**. Posso ajudar você a planejar sua visita à Ilha do Amor!\n\n"
                "Experimente perguntar:\n"
                "• *O que fazer em São Luís em um dia?*\n"
                "• *Quais museus posso visitar?*\n"
                "• *Quais lugares são bons para ir com crianças?*\n"
                "• *Onde comer comida típica maranhense?*\n"
                "• *Quais os próximos eventos culturais?*"
            )

    return {
        "answer": answer,
        "provider": "Guia SLZ Local Engine",
        "places": [
            {
                "id": p.id,
                "name": p.name,
                "neighborhood": p.neighborhood,
                "category": p.category.name if p.category else "",
                "url": f"/locais/{p.id}",
                "image_url": p.image_url,
            }
            for p in suggested_places
        ],
    }


def ask_assistant(question: str) -> dict:
    """Responde dúvidas turísticas via API de IA (quando configurada) ou motor local."""
    ai_text = _try_openai(question)
    local_data = _local_assistant_reply(question)
    if ai_text:
        return {
            "answer": ai_text,
            "provider": f"IA ({current_app.config.get('OPENAI_MODEL')})",
            "places": local_data["places"],
        }
    return local_data
