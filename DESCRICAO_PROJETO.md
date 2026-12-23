# Descrição Detalhada do Projeto — Guia SLZ

**Guia SLZ — Guia Turístico de São Luís do Maranhão** é uma aplicação web completa projetada para ajudar turistas brasileiros e visitantes a descobrir pontos turísticos, praias, restaurantes, eventos culturais, roteiros personalizados e experiências turísticas reserváveis na capital maranhense.

O sistema foi construído como um **monólito modular com Flask Blueprints**, utilizando **Python, Flask, PostgreSQL, SQLAlchemy, Flask-Migrate (Alembic), Bootstrap 5, Redis, Gunicorn e Nginx**, cobrindo todas as cinco etapas evolutivas (**V1 a V5**) do blueprint original.

---

## 1. Visão Geral e Objetivos

- **Público-alvo:** turistas em visita a São Luís do Maranhão, moradores em busca de lazer/cultura, administradores de conteúdo e parceiros comerciais locais (agências, guias, restaurantes, hotéis e transportes).
- **Proposta de valor:** centralizar em uma única plataforma a descoberta de atrações gratuitas e pagas, a criação de roteiros com mapa interativo, a agenda cultural da cidade, recomendações inteligentes e a reserva direta de passeios com parceiros locais.
- **Idioma e localização:** interface, formulários, mensagens de erro, validações e dados iniciais 100% em **Português Brasileiro (PT-BR)**, com valores em **Real (`R$`)**.

---

## 2. Stack Tecnológica

### Back-end
- **Python 3.12+ / 3.14** com **Flask 3.1** (`create_app` factory em `app/__init__.py`).
- **Flask-SQLAlchemy** + **SQLAlchemy 2** para mapeamento objeto-relacional (ORM).
- **Flask-Migrate (Alembic)** para versionamento e migração do esquema de banco.
- **Flask-WTF / WTForms** para formulários tipados, validação de entrada e proteção CSRF global.
- **Flask-Login** + **Flask-Bcrypt** + **email-validator** para autenticação, sessões e hash seguro de senhas.
- **Pillow** para validação, redimensionamento (`thumbnail`) e otimização de imagens enviadas.
- **geopy** (Nominatim / OpenStreetMap) + cálculo Haversine para geolocalização e atrativos próximos.
- **Flask-Limiter** (com suporte a **Redis**), **Flask-CORS**, **Flask-Mail**, **requests** e **stripe**.

### Front-end
- **Jinja2** com herança de templates (`app/templates/base.html`).
- **Bootstrap 5.3** + **Bootstrap Icons**.
- **Leaflet.js + OpenStreetMap** para mapas interativos gerais, mini-mapas de locais e traçado de rotas em roteiros.
- **Chart.js** para gráficos analíticos no painel administrativo.
- **Tipografia:** `Plus Jakarta Sans` (títulos e destaques) e `DM Sans` (texto corrido, controles e números tabulares).

### Infraestrutura e Banco de Dados
- **PostgreSQL 16** (banco principal em produção e Docker Compose; fallback automático para **SQLite** em desenvolvimento local quando `DATABASE_URL` não está definida).
- **Redis 7** (armazenamento de rate limiting e base para filas assíncronas futuras).
- **Gunicorn** (servidor WSGI multi-worker).
- **Nginx 1.27** (proxy reverso HTTP servindo `/static/` e `/static/uploads/`).
- **Docker & Docker Compose** com build multi-stage e usuário não-root (`guiaslz`).

---

## 3. Arquitetura da Aplicação

O projeto adota o padrão **Application Factory** (`create_app(config_name)` em `app/__init__.py`) combinado com separação clara em camadas:

1. **Configuração (`config.py`):** define `DevelopmentConfig`, `TestingConfig` e `ProductionConfig`, carregando variáveis via `.env` e normalizando automaticamente `postgres://` e `postgresql://` para `postgresql+psycopg2://`.
2. **Extensões (`app/extensions.py`):** instancia `db`, `migrate`, `login_manager`, `bcrypt`, `csrf`, `limiter`, `cors` e `mail` sem acoplá-las a um único objeto global de aplicação.
3. **Modelos (`app/models/`):** 17 classes SQLAlchemy divididas por domínio (`category.py`, `place.py`, `user.py`, `review.py`, `favorite.py`, `itinerary.py`, `event.py`, `notification.py`, `partner.py`, `reservation.py`).
4. **Formulários (`app/forms.py`):** classes `FlaskForm` centralizadas para autenticação, perfil, CRUD administrativo, avaliações, roteiros, eventos, parceiros, serviços e reservas.
5. **Blueprints (`app/blueprints/`):** 10 módulos independentes registrados com prefixos claros:
   - `main` (`/`): página inicial, mapa interativo (`/mapa`), API JSON de locais (`/api/locais`), guia por regiões (`/regioes`), assistente turístico (`/assistente` e `/api/assistente`), notificações (`/notificacoes`) e página institucional (`/sobre`).
   - `auth` (`/auth`): cadastro, login, logout, edição de perfil, alteração de senha e ajuste de preferências de viagem.
   - `places` (`/locais`): listagem paginada com busca textual, filtro por categoria/região/bairro, ordenação, página de detalhes com registro de visualizações (`PlaceView`) e denúncia de dados incorretos.
   - `reviews` (`/avaliacoes`): criação, atualização, exclusão e denúncia de avaliações de locais, além de avaliações de passeios com resposta do parceiro.
   - `favorites` (`/favoritos`): listagem de favoritos e alternância (`toggle`) via formulário ou JSON.
   - `itineraries` (`/roteiros`): criação, edição, exclusão, visualização pública/privada, adição/remoção de paradas e reordenação (`up`/`down`).
   - `events` (`/eventos`): agenda cultural com filtros (busca, categoria, data e gratuidade), detalhes e criação de lembrete nas notificações.
   - `partners` (`/parceiros`): vitrine do marketplace, detalhes de passeios, solicitação de credenciamento de parceiro, painel do parceiro e CRUD de serviços.
   - `reservations` (`/reservas`): criação de reserva com cálculo dinâmico por participante, checkout (PIX/Cartão simulados ou Stripe modo teste) e cancelamento com reembolso.
   - `admin` (`/admin`): dashboard analítico com Chart.js, CRUD de categorias/locais/eventos, fila de moderação (denúncias e avaliações), aprovação/rejeição de parceiros e listagem de usuários.
6. **Serviços (`app/services/`):** regras de negócio reutilizáveis desacopladas das rotas HTTP.

---

## 4. Estrutura de Diretórios e Arquivos

```text
guia-slz/
├── app/
│   ├── __init__.py                 # Application factory, blueprints, erros 403/404/500 e CLI `flask seed`
│   ├── extensions.py               # Instâncias das extensões Flask
│   ├── forms.py                    # Formulários WTForms (V1–V5)
│   ├── models/                     # 17 modelos SQLAlchemy
│   ├── blueprints/                 # 10 blueprints por domínio
│   ├── services/                   # assistant, maps, notification, payment, recommendation, uploads
│   ├── templates/                  # Templates Jinja2 + Bootstrap 5 por módulo
│   └── static/
│       ├── css/style.css           # Sistema de design e tokens visuais
│       ├── js/app.js               # Helpers CSRF, alertas e cálculo de reservas
│       ├── img/places/             # 17 ilustrações SVG planas locais
│       └── uploads/                # Imagens enviadas por admin/parceiros
├── migrations/                     # Histórico Alembic (`07be8dbedb92_initial_guia_slz_schema_v1_v5.py`)
├── nginx/default.conf              # Configuração do proxy reverso Nginx
├── tests/test_guia_slz.py          # Suíte pytest cobrindo V1–V5
├── config.py                       # Configurações por ambiente
├── run.py                          # Ponto de entrada WSGI/CLI (`app`)
├── seed.py                         # Carga inicial de dados reais de São Luís e SVGs
├── requirements.txt                # Dependências Python
├── Dockerfile                      # Build multi-stage com usuário não-root
├── docker-entrypoint.sh            # Espera ativa do PostgreSQL, `db upgrade` e `seed`
├── docker-compose.yml              # Orquestração db, redis, web, nginx e pgadmin
├── pytest.ini                      # Configuração do pytest
├── .env.example                    # Modelo de variáveis de ambiente
├── .dockerignore                   # Exclusões de build Docker
├── .gitignore                      # Exclusões Git
└── README.md                       # Documentação técnica e diagramas Mermaid
```

---

## 5. Funcionalidades por Versão (V1 a V5)

### V1 — Guia SLZ Básico (MVP)
- Catálogo público de pontos turísticos com foto, descrição, endereço, horário e categoria.
- Painel administrativo protegido por perfil `admin` para cadastro, edição e exclusão de categorias e locais.
- Upload seguro de imagens com validação de extensão e redimensionamento automático via Pillow (`app/services/uploads.py`).

### V2 — Guia SLZ Interativo
- Sistema completo de contas (`User`) com papéis `tourist`, `partner` e `admin`.
- Avaliações de 1 a 5 estrelas com comentário, média e contagem por local.
- Sistema de favoritos (`Favorite`) com vínculo único por usuário e local.
- Pesquisa textual (`ILIKE` em nome, descrição, bairro e endereço), filtros combinados por categoria/região/bairro, ordenação (`avaliacao`, `destaque`, `nome`, `recentes`) e paginação.
- Informações complementares nos locais: bairro, região, telefone, site oficial, Instagram, taxa de entrada e acessibilidade.

### V3 — Guia SLZ Personalizado
- **Roteiros turísticos (`Itinerary` e `ItineraryPlace`):** criação de roteiros públicos ou privados, adição de paradas com duração estimada e notas, reordenação da sequência de visitas e cálculo automático da duração total.
- **Mapa interativo:** visualização de todos os pontos georreferenciados no Leaflet/OpenStreetMap com filtro por categoria, popups interativos e lista lateral sincronizada.
- **Guia por regiões:** organização de São Luís em 4 grandes áreas (*Centro Histórico*, *Litoral e Praias*, *Zona Moderna e Gastronômica* e *Arredores e Cultura Popular*) com contagem de atrações e links por bairro.
- **Eventos culturais (`Event`):** listagem com filtro por texto, categoria, data inicial e entrada gratuita, além de página de detalhes.

### V4 — Guia SLZ Inteligente
- **Motor de recomendações (`app/services/recommendation.py`):** pontua pontos turísticos combinando `UserPreference` (pesos 1–5 por categoria), `Favorite`, `Review` e `PlaceView`, priorizando novas descobertas para o usuário autenticado.
- **Assistente turístico (`/assistente` e `/api/assistente`):** responde dúvidas sobre roteiros de 1 dia, museus, praias, gastronomia, passeios com crianças e eventos. Utiliza a API da OpenAI quando `OPENAI_API_KEY` está configurada e conta com motor local inteligente baseado nos dados reais do banco para funcionar mesmo offline.
- **Notificações (`Notification`):** alertas in-app para criação de roteiros, lembretes de eventos, novos locais cadastrados, confirmação/cancelamento de reservas e status de parceiros.
- **Denúncias e moderação (`Report`):** envio de avisos sobre dados incorretos ou avaliações impróprias, com fila administrativa para aprovar, rejeitar, resolver ou descartar.
- **Dashboard administrativo:** métricas consolidadas (usuários, locais, roteiros, receita do marketplace) e gráficos Chart.js de locais mais visualizados e categorias populares.

### V5 — Guia SLZ Marketplace
- **Credenciamento de parceiros (`Partner`):** solicitação para agências, guias, restaurantes, hotéis, transportes e organizadores de passeios, com fluxo de aprovação/rejeição pelo admin.
- **Painel do parceiro:** indicadores de serviços, reservas recebidas e receita confirmada, além de CRUD completo de passeios/serviços (`Service`).
- **Reservas e pagamentos (`Reservation` e `Payment`):** seleção de data, quantidade de participantes (validando limite por saída), cálculo automático do total, checkout com PIX/Cartão simulados ou Stripe em modo teste (`STRIPE_SECRET_KEY`) e cancelamento com registro de reembolso.
- **Avaliações de serviços (`PartnerReview`):** notas e comentários nos passeios com campo para resposta oficial do parceiro.

---

## 6. Modelagem do Banco de Dados (17 Tabelas)

| Tabela | Arquivo | Função principal |
|---|---|---|
| `categories` | `app/models/category.py` | Categorias de locais, eventos e preferências |
| `places` | `app/models/place.py` | Pontos turísticos, metadados V2 e coordenadas V3 |
| `users` | `app/models/user.py` | Contas de turistas, parceiros e administradores |
| `user_preferences` | `app/models/user.py` | Nível de interesse (1–5) do usuário por categoria |
| `reviews` | `app/models/review.py` | Avaliações de locais com status de moderação |
| `partner_reviews` | `app/models/review.py` | Avaliações de serviços com resposta do parceiro |
| `favorites` | `app/models/favorite.py` | Relação N:N de locais favoritados por usuário |
| `itineraries` | `app/models/itinerary.py` | Roteiros personalizados |
| `itinerary_places` | `app/models/itinerary.py` | Paradas ordenadas e duração estimada do roteiro |
| `events` | `app/models/event.py` | Eventos culturais, datas, local e valor |
| `notifications` | `app/models/notification.py` | Caixa de notificações do usuário |
| `reports` | `app/models/notification.py` | Denúncias de avaliações ou dados desatualizados |
| `place_views` | `app/models/notification.py` | Histórico de visualizações para analytics e recomendações |
| `partners` | `app/models/partner.py` | Perfis comerciais e status de aprovação |
| `services` | `app/models/partner.py` | Passeios e experiências ofertadas no marketplace |
| `reservations` | `app/models/reservation.py` | Solicitações e confirmações de reservas |
| `payments` | `app/models/reservation.py` | Registro de transações e reembolsos |

---

## 7. Sistema de Design e Interface (UI/UX)

A interface foi projetada com foco em descoberta turística rápida e legibilidade, inspirada em plataformas de viagens e passeios:

- **Paleta de cores:**
  - Branco Galeria (`#FFFFFF`) para cabeçalho, páginas de detalhes e painéis de reserva.
  - Pedra Calcária (`#F4F4F2`) para fundo neutro das listagens.
  - Grafite Centro (`#1A202C`) para títulos e valores.
  - Ardósia Marinha (`#5A6475`) para metadados.
  - Coral Guaraná (`#E6482E`) para ações principais (busca, **Abrir mapa**, estrelas e **Reservar**).
  - Azul Atlântico (`#0B5FFF`) para links e foco.
- **Componentes principais:**
  - Cabeçalho fixo com barra de busca em pílula integrada e subnavegação direta.
  - Barra horizontal de chips de filtro + botão **Abrir mapa**.
  - Grade de 4 colunas (`g-4`) com imagem `16:10`, botão circular de favorito e rodapé dividido (avaliação à esquerda, entrada/preço à direita).
  - Agenda cultural em linhas editoriais horizontais com bloco de data.
  - Páginas de detalhe com galeria bento assimétrica de 3 blocos, âncoras internas e coluna lateral fixa (`booking-rail`).
  - Ilustrações SVG planas locais em `app/static/img/places/` para garantir carregamento imediato mesmo sem imagens externas.

---

## 8. Infraestrutura Docker e Execução

### Serviços definidos em `docker-compose.yml`
1. `db` (`postgres:16-alpine`): banco PostgreSQL 16 com volume persistente `pgdata` e healthcheck `pg_isready`.
2. `redis` (`redis:7-alpine`): cache/rate limiting com persistência AOF (`redisdata`) e healthcheck `redis-cli ping`.
3. `web` (`guia-slz:latest` via `Dockerfile`): imagem multi-stage em `python:3.12-slim`, usuário não-root `guiaslz`, espera ativa do PostgreSQL em `docker-entrypoint.sh`, execução automática de `flask db upgrade` e `flask seed`, servida por Gunicorn na porta `5000`.
4. `nginx` (`nginx:1.27-alpine`): proxy reverso na porta `80` servindo `/static/` (`no-cache, must-revalidate`) e `/static/uploads/`, encaminhando requisições dinâmicas para `web:5000`.
5. `pgadmin` (`dpage/pgadmin4:8`, perfil opcional `tools`): interface web para inspeção do PostgreSQL na porta `5050`.

### Contas de demonstração criadas pelo `seed.py`
| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | `admin@guiaslz.com.br` | `admin123` |
| Turista | `maria@exemplo.com` | `turista123` |
| Parceiro | `parceiro@ilhatour.com.br` | `parceiro123` |

---

## 9. Testes e Verificações

- **Suíte automatizada (`tests/test_guia_slz.py`):** 7 testes `pytest` cobrindo listagem e filtros públicos (V1), controle de acesso e CRUD admin (V1), cadastro/avaliações/favoritos (V2), mapa/eventos/roteiros com reordenação (V3), assistente e dashboard admin (V4) e fluxo completo de reserva, pagamento e cancelamento com reembolso (V5).
- **Execução no ambiente local e Docker:** migrations aplicadas no PostgreSQL (`07be8dbedb92`), seed executado e endpoints principais validados com retorno HTTP `200` via Nginx e Gunicorn.

---

## 10. Limitações Atuais e Próximos Passos

### Limitações conhecidas
- **Pagamentos:** checkout em modo sandbox/simulação; ainda não há webhook `/webhooks/stripe` nem chamada real a `stripe.Refund.create(...)` no estorno.
- **E-mails e filas:** `Flask-Mail` está inicializado como extensão, mas notificações são apenas in-app e não há worker Celery ativo.
- **Fluxos administrativos/parceiro:** falta rota de edição de eventos (`edit_event`) no admin, controle de vagas acumuladas por data em reservas e botões para o parceiro concluir/cancelar reservas no próprio painel.
- **Performance:** `Place.average_rating` e `Place.review_count` consultam avaliações por instância ao renderizar listagens (padrão N+1 em escala).
- **Deploy serverless (ex.: Vercel):** o projeto foi estruturado para servidor contínuo/Docker (usa `instance/` e `app/static/uploads/` graváveis em disco). Para deploy serverless, é necessário configurar o entrypoint em `pyproject.toml` (`[tool.vercel] entrypoint = "run:app"`), apontar escrita local para `/tmp` ou object storage externo e conectar a um PostgreSQL gerenciado via `DATABASE_URL`.

### Próximos passos recomendados
1. Adicionar `.env` dedicado de produção com `SECRET_KEY` forte, TLS/HTTPS no Nginx e `SESSION_COOKIE_SECURE=true`.
2. Implementar edição de eventos no admin, controle de lotação por data e gestão de status de reservas pelo parceiro.
3. Integrar webhook Stripe real, estorno via SDK e envio assíncrono de e-mails com Celery + Redis.
4. Otimizar agregações de avaliações em `Place` e migrar uploads para S3/MinIO em ambientes multi-instância.
5. Expandir a suíte de testes para cobrir uploads Pillow, moderação de denúncias, aprovação de parceiros e respostas em `PartnerReview`.
