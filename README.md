# Guia SLZ — Guia Turístico de São Luís do Maranhão

Plataforma web completa para descoberta, planejamento de roteiros, agenda cultural, recomendações inteligentes e marketplace turístico de **São Luís do Maranhão**, construída em **monólito modular com Flask Blueprints**.

**Stack principal:** Python 3.12+ • Flask 3.1 • PostgreSQL 16 • SQLAlchemy 2 • Flask-Migrate (Alembic) • Bootstrap 5 • Redis • Nginx • Docker

---

## 1. Tudo que foi construído

O projeto implementa integralmente as cinco versões evolutivas do blueprint:

| Versão | Escopo | O que está implementado |
|---|---|---|
| **V1 — Básico (MVP)** | Catálogo e Admin | Listagem pública, página individual de atração, filtro por categoria, painel admin com CRUD de categorias e locais, upload e redimensionamento de imagens com Pillow. |
| **V2 — Interativo** | Comunidade e Busca | Cadastro, login/logout (`Flask-Login` + `Flask-Bcrypt`), edição de perfil e senha, avaliações (1–5 estrelas + comentários), favoritos (`N:N`), busca textual, filtros por bairro/região, ordenação por avaliação e paginação. |
| **V3 — Personalizado** | Roteiros, Mapa e Eventos | CRUD de roteiros com adição/remoção/reordenação de paradas e cálculo de duração total; mapa interativo com **Leaflet / OpenStreetMap** (`/mapa` e `/api/locais`); guia por regiões (`/regioes`); agenda de eventos culturais com filtros e lembretes. |
| **V4 — Inteligente** | Recomendações, IA e Analytics | Motor de recomendações (`UserPreference`, `Favorite`, `Review`, `PlaceView`); assistente turístico (`/assistente` + `/api/assistente`) com suporte opcional à API OpenAI e fallback local offline; notificações in-app; denúncias e fila de moderação; dashboard admin com gráficos **Chart.js**. |
| **V5 — Marketplace** | Parceiros, Reservas e Pagamentos | Solicitação e aprovação de parceiros; painel do parceiro com CRUD de serviços e acompanhamento de receita/reservas; fluxo de reserva com cálculo dinâmico; checkout (PIX/Cartão simulados + suporte opcional ao **Stripe** em modo teste); cancelamento com reembolso; avaliações de passeios com resposta do parceiro. |
| **Infraestrutura** | Containers e Produção | `Dockerfile` multi-stage (usuário não-root + healthcheck), `docker-compose.yml` com PostgreSQL 16, Redis 7, Gunicorn, Nginx e perfil opcional para pgAdmin, além de `docker-entrypoint.sh` aplicando migrations e seed automaticamente. |

---

## 2. Arquitetura do Sistema

### 2.1 Fluxo de Requisições e Infraestrutura Docker

```mermaid
flowchart LR
    U["Navegador / Cliente HTTP"] -->|HTTP :80| N["Nginx 1.27 (Proxy Reverso)"]
    N -->|"/static/ e /static/uploads/"| ST["Arquivos Estáticos e Uploads"]
    N -->|"Proxy :5000"| W["Gunicorn + Flask (app: create_app)"]

    subgraph APP["Monólito Modular Flask"]
        W --> BP["Blueprints (10 módulos)"]
        BP --> SRV["Services (Regras de Negócio)"]
        SRV --> ORM["SQLAlchemy + Alembic"]
    end

    ORM -->|TCP :5432| PG[("PostgreSQL 16")]
    W -->|"Rate Limit :6379"| RD[("Redis 7")]

    SRV -.->|"Opcional: OPENAI_API_KEY"| OAI["OpenAI API"]
    SRV -.->|"Opcional: STRIPE_SECRET_KEY"| STR["Stripe API"]
    SRV -.->|"Opcional: geopy"| NOM["OpenStreetMap Nominatim"]
```

### 2.2 Organização de Diretórios e Módulos

```mermaid
flowchart TD
    ROOT["guia-slz/"] --> RUN["run.py (Entrypoint WSGI/CLI)"]
    ROOT --> CFG["config.py (Dev, Test, Prod + Normalização PG)"]
    ROOT --> SEED["seed.py (Dados reais SLZ + Banners SVG)"]
    ROOT --> DOCK["Dockerfile + docker-compose.yml + nginx/"]
    ROOT --> MIG["migrations/ (Alembic / Flask-Migrate)"]
    ROOT --> TST["tests/test_guia_slz.py (Pytest V1-V5)"]
    ROOT --> APP["app/"]

    APP --> INIT["__init__.py (Application Factory + CLI seed)"]
    APP --> EXT["extensions.py (db, migrate, login, bcrypt, csrf, limiter, cors, mail)"]
    APP --> FRM["forms.py (WTForms V1-V5)"]
    APP --> MOD["models/ (17 tabelas SQLAlchemy)"]
    APP --> BLP["blueprints/ (Rotas por domínio)"]
    APP --> SRV["services/ (Lógica isolada)"]
    APP --> TPL["templates/ (Jinja2 + Bootstrap 5)"]
    APP --> STC["static/ (CSS, JS, SVG locais, uploads)"]

    BLP --> B1["main, auth, places, reviews, favorites"]
    BLP --> B2["itineraries, events, partners, reservations, admin"]
    SRV --> S1["recommendation.py, assistant.py, maps.py"]
    SRV --> S2["notification.py, payment.py, uploads.py"]
```

### 2.3 Modelo de Dados (17 Tabelas — V1 a V5)

```mermaid
erDiagram
    users ||--o{ reviews : "escreve"
    users ||--o{ favorites : "salva"
    users ||--o{ itineraries : "cria"
    users ||--o{ user_preferences : "define"
    users ||--o{ notifications : "recebe"
    users ||--o{ reports : "envia"
    users ||--o| partners : "possui perfil"
    users ||--o{ reservations : "solicita"
    users ||--o{ partner_reviews : "avalia"

    categories ||--o{ places : "classifica"
    categories ||--o{ events : "classifica"
    categories ||--o{ user_preferences : "pondera"

    places ||--o{ reviews : "recebe"
    places ||--o{ favorites : "marcado em"
    places ||--o{ itinerary_places : "compoe"
    places ||--o{ place_views : "registra"
    places ||--o{ reports : "reportado em"

    itineraries ||--o{ itinerary_places : "contem"
    reviews ||--o{ reports : "denunciada em"

    partners ||--o{ services : "oferece"
    services ||--o{ reservations : "recebe"
    services ||--o{ partner_reviews : "avaliado em"
    reservations ||--o| payments : "paga via"
```

### 2.4 Fluxo de Reserva, Pagamento e Notificação (V5)

```mermaid
sequenceDiagram
    actor Turista
    participant ResBP as "Blueprint reservations"
    participant PaySrv as "services/payment.py"
    participant NotifSrv as "services/notification.py"
    participant DB as "PostgreSQL"

    Turista->>ResBP: POST /reservas/servicos/{id}/reservar
    ResBP->>DB: Cria Reservation (status=pending, total_price)
    ResBP-->>Turista: Redireciona para /reservas/{id}/pagamento

    Turista->>ResBP: POST /reservas/{id}/pagamento (pix | card | stripe_test)
    ResBP->>PaySrv: process_payment(reservation, method)
    PaySrv->>DB: Registra Payment (approved) e atualiza Reservation (confirmed)
    ResBP->>NotifSrv: notify_user(turista) e notify_user(parceiro)
    ResBP-->>Turista: Exibe reserva confirmada e transaction_id
```

---

## 3. Mapa dos Principais Arquivos

| Arquivo / Pasta | Responsabilidade |
|---|---|
| `app/__init__.py` | `create_app()`, registro dos 10 blueprints, handlers de erro (`403`, `404`, `500`), context processor global (`nav_categories`) e comando `flask seed`. |
| `app/extensions.py` | Instancia `db`, `migrate`, `login_manager`, `bcrypt`, `csrf`, `limiter`, `cors` e `mail`. |
| `app/forms.py` | Formulários `FlaskForm` com validação para login, cadastro, perfil, categorias, locais, avaliações, roteiros, eventos, parceiros, serviços e reservas. |
| `app/models/` | Modelos SQLAlchemy divididos por domínio (`category.py`, `place.py`, `user.py`, `review.py`, `favorite.py`, `itinerary.py`, `event.py`, `notification.py`, `partner.py`, `reservation.py`). |
| `app/blueprints/` | Controladores HTTP isolados por responsabilidade (`main`, `auth`, `places`, `reviews`, `favorites`, `itineraries`, `events`, `partners`, `reservations`, `admin`). |
| `app/services/recommendation.py` | Motor de recomendação V4 ponderando preferências, favoritos, avaliações e visualizações. |
| `app/services/assistant.py` | Assistente turístico V4 com integração opcional à OpenAI e motor local baseado nos registros do banco. |
| `app/services/maps.py` | Cálculo de distância Haversine, agrupamento regional de São Luís e geocodificação opcional via Nominatim (`geopy`). |
| `app/services/payment.py` | Processamento de pagamentos (simulador PIX/cartão + Stripe em modo teste) e estorno/cancelamento. |
| `app/services/uploads.py` | Decorators `admin_required` e `partner_required`, `slugify` e upload seguro de imagens com Pillow. |
| `config.py` | Configurações `DevelopmentConfig`, `TestingConfig` e `ProductionConfig`, com normalização automática de `postgresql://` para `postgresql+psycopg2://`. |
| `seed.py` | Popula categorias, usuários demo, 12 pontos turísticos reais de São Luís, eventos, roteiro, parceiro, serviços e gera 17 ilustrações SVG planas locais. |
| `Dockerfile` & `docker-entrypoint.sh` | Build multi-stage com `python:3.12-slim`, usuário não-root `guiaslz`, espera ativa do PostgreSQL, `flask db upgrade`, seed opcional e Gunicorn. |
| `docker-compose.yml` & `nginx/default.conf` | Orquestração dos containers `db`, `redis`, `web`, `nginx` (com `Cache-Control: no-cache, must-revalidate` para `/static/`) e `pgadmin` (profile `tools`). |
| `tests/test_guia_slz.py` | Suíte `pytest` cobrindo fluxos principais de V1 a V5. |

### 3.1 Sistema de Design e Interface (UI/UX)

- **Paleta:** Branco Galeria (`#FFFFFF`), Pedra Calcária (`#F4F4F2`), Grafite Centro (`#1A202C`), Ardósia Marinha (`#5A6475`), Coral Guaraná (`#E6482E`) e Azul Atlântico (`#0B5FFF`) — visual limpo, sem gradientes e sem sombras pesadas.
- **Tipografia:** `Plus Jakarta Sans` (títulos e seções) + `DM Sans` (corpo, filtros e números tabulares em preços/notas).
- **Padrões de Layout:**
  - Cabeçalho branco com busca em pílula integrada (`base.html` com cache-busting `?v=` para CSS/JS) e subnavegação direta.
  - Home e catálogo (`main/index.html`, `places/list.html`, `partners/marketplace.html`) com chips horizontais, botão **Abrir mapa**, grade de 4 colunas (`g-4`) e ritmo variado com linhas editoriais para agenda cultural.
  - Páginas de detalhe (`places/detail.html`, `partners/service_detail.html`) com galeria bento assimétrica de 3 blocos, âncoras internas e coluna lateral fixa (`booking-rail`).
  - Ilustrações SVG locais geradas sem `<linearGradient>` em `app/static/img/places/` (versionadas via `?v=2` em `Place.image_url`).

---

## 4. Como Executar

### Opção 1: Docker Compose (Recomendado — PostgreSQL + Redis + Gunicorn + Nginx)

```bash
docker compose up -d --build
```

- **Via Nginx:** `http://localhost`
- **Direto no Gunicorn:** `http://localhost:5000`
- **pgAdmin (opcional):** `docker compose --profile tools up -d` → `http://localhost:5050`
- **Ver logs:** `docker compose logs -f web`

### Opção 2: Execução Local (Virtualenv)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Ajuste DATABASE_URL no .env para PostgreSQL ou remova para usar SQLite local
flask --app run.py db upgrade
flask --app run.py seed
flask --app run.py run --debug
```

### Contas de Demonstração (criadas pelo `seed.py`)

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | `admin@guiaslz.com.br` | `admin123` |
| Turista | `maria@exemplo.com` | `turista123` |
| Parceiro | `parceiro@ilhatour.com.br` | `parceiro123` |

### Testes Automatizados

```bash
.venv/bin/pytest -v
```

---

## 5. Falhas Conhecidas e Limitações Atuais

Esta seção documenta lacunas reais do estado atual para orientar manutenção e novos agentes:

1. **Pagamentos e Webhooks (V5):**
   - `app/services/payment.py` aprova transações PIX/cartão de forma simulada e chama `stripe.PaymentIntent.create` apenas quando `STRIPE_SECRET_KEY` está configurada, mas **ainda não há endpoint de webhook Stripe** (`/webhooks/stripe`) para confirmação assíncrona real nem integração com gateway PIX real.
   - `refund_payment` apenas marca o registro `Payment.status = "refunded"` no banco, sem disparar `stripe.Refund.create(...)`.
2. **E-mails e Tarefas Assíncronas (V4):**
   - `Flask-Mail` (`mail`) está inicializado em `app/extensions.py`, porém **não há envio real de e-mails** (notificações são gravadas apenas na tabela `notifications`).
   - **Celery** não foi configurado com um worker/app dedicado; lembretes de eventos e notificações em massa ocorrem de forma síncrona na requisição HTTP.
3. **Lacunas de CRUD e Fluxo Operacional:**
   - **Eventos no Admin (`app/blueprints/admin/routes.py`):** possui listagem, criação e exclusão, mas **ainda não tem rota/template para editar eventos** (`edit_event`).
   - **Painel do Parceiro (`app/blueprints/partners/routes.py`):** o parceiro visualiza reservas recebidas, mas **ainda não tem ações para confirmar/concluir/cancelar** uma reserva pelo painel, nem controle de capacidade máxima por data (`Service.max_participants` valida apenas a quantidade por pedido, sem somar reservas já confirmadas na mesma data).
   - **Edição do perfil do estabelecimento pelo parceiro:** o parceiro pode atualizar dados em `/parceiros/cadastro`, mas não há link direto no dashboard do parceiro para editar o estabelecimento.
4. **Performance e Consultas:**
   - Em `app/models/place.py`, as propriedades `average_rating` e `review_count` executam queries por instância ao renderizar cards, o que gera padrão N+1 em listagens grandes.
   - `notify_all_users` itera por todos os usuários ativos de forma síncrona; para bases grandes, deve ir para fila assíncrona.
5. **Segurança e Configuração de Produção:**
   - `docker-compose.yml` referencia `.env.example` e define `SESSION_COOKIE_SECURE=false` por padrão para funcionar em `http://localhost`. Em produção real com domínio e HTTPS, deve-se usar `.env` dedicado com `SECRET_KEY` forte, `SESSION_COOKIE_SECURE=true`, `CORS` restrito ao domínio oficial e TLS no Nginx.
   - O endpoint `/api/assistente` exige token CSRF via cabeçalho `X-CSRFToken` (enviado pelo front-end); integrações externas sem sessão precisarão de autenticação por token/API key ou isenção explícita.
6. **Avisos e Cobertura de Testes:**
   - `WTForms` emite 4 `DeprecationWarning` por uso de tuplas em `SelectField.choices` (previsto para remoção no WTForms 3.4).
   - A suíte atual (`tests/test_guia_slz.py`, 7 testes) não cobre ainda: upload real de imagens via Pillow (`save_uploaded_image`), moderação de denúncias no admin, aprovação/rejeição de parceiros, edição/exclusão de roteiros/locais e fluxo completo de resposta do parceiro em `PartnerReview`.

---

## 6. Próximos Passos Recomendados

1. **Hardening de Produção & Segurança:**
   - Criar `.env` próprio fora do versionamento, habilitar HTTPS/TLS no Nginx (`443`) e ativar `SESSION_COOKIE_SECURE=true`.
   - Configurar `flask-limiter` com políticas específicas em rotas sensíveis (`/auth/login`, `/auth/cadastro`, `/api/assistente`).
2. **Completar Fluxos de Negócio (V4 & V5):**
   - Adicionar `edit_event` no blueprint `admin` e controle de estoque/vagas por data em `create_reservation`.
   - Permitir ao parceiro gerenciar status das reservas (`confirmed` → `completed` / `cancelled`) no painel.
   - Implementar webhook Stripe (`/webhooks/stripe`) e estorno real via SDK Stripe quando `payment_method == "stripe_test"`.
   - Adicionar worker **Celery + Redis** para envio de e-mails transacionais (`Flask-Mail`) e disparo assíncrono de lembretes de eventos.
3. **Otimização e Observabilidade:**
   - Eliminar N+1 em `Place.average_rating` / `review_count` usando subqueries/colunas denormalizadas ou cache em Redis.
   - Migrar armazenamento de imagens enviadas (`uploads/`) para object storage (S3/MinIO) em deploys multi-instância.
   - Adicionar logging estruturado em JSON e monitoramento de métricas.
4. **Qualidade de Código e Testes:**
   - Expandir `tests/` para cobrir upload Pillow, moderação, aprovação de parceiros, resposta de avaliações e limite de vagas.
   - Atualizar `SelectField.choices` para eliminar os avisos de depreciação do WTForms.
