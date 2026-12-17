
# Guia SLZ — Blueprint do Projeto
## Guia Turístico de São Luís do Maranhão

**Stack:** Python, Flask, PostgreSQL, SQLAlchemy e Bootstrap 5.

---

## 1. Visão geral

O Guia SLZ é uma aplicação web que funciona como um guia turístico digital de São Luís do Maranhão.

O objetivo é permitir que turistas descubram pontos turísticos, praias, restaurantes, eventos, passeios e experiências culturais da cidade.

O projeto será desenvolvido em cinco versões evolutivas, começando com um CRUD simples e chegando a uma plataforma turística com recomendações, reservas e marketplace.

---

## 2. Roadmap das versões

| Versão | Nome | Complexidade |
|---|---|---|
| V1 | Guia SLZ Básico | Iniciante |
| V2 | Guia SLZ Interativo | Intermediário |
| V3 | Guia SLZ Personalizado | Intermediário+ |
| V4 | Guia SLZ Inteligente | Avançado |
| V5 | Guia SLZ Marketplace | Avançado+ |

---

# V1 — Guia SLZ Básico (MVP)

**Objetivo:** desenvolver um catálogo de pontos turísticos com páginas públicas e painel administrativo.

### Funcionalidades

#### Área pública
- Página inicial.
- Listagem de pontos turísticos.
- Página individual de cada atração.
- Exibição de fotos, descrição, endereço e horários.
- Filtro por categoria.

#### Painel administrativo
- Cadastro de pontos turísticos.
- Edição de pontos turísticos.
- Exclusão de pontos turísticos.
- Cadastro de categorias.
- Upload de imagens.

### Categorias
- Praias.
- Centro histórico.
- Museus.
- Igrejas.
- Parques e praças.
- Gastronomia.
- Cultura e lazer.

### Modelagem do banco

#### Tabela: `categories`

| Campo | Tipo |
|---|---|
| id | SERIAL PRIMARY KEY |
| name | VARCHAR(100) |
| description | TEXT |

#### Tabela: `places`

| Campo | Tipo |
|---|---|
| id | SERIAL PRIMARY KEY |
| name | VARCHAR(150) |
| description | TEXT |
| address | VARCHAR(255) |
| opening_hours | VARCHAR(150) |
| image | VARCHAR(255) |
| category_id | INTEGER FK |
| created_at | TIMESTAMP |

### Dependências

```bash
pip install flask
pip install flask-sqlalchemy
pip install flask-migrate
pip install psycopg2-binary
pip install flask-wtf
pip install python-dotenv
pip install pillow
```

### Tecnologias
- Flask.
- PostgreSQL.
- Flask-SQLAlchemy.
- Flask-Migrate.
- Flask-WTF.
- Bootstrap 5.
- Jinja2.
- HTML, CSS e JavaScript.

### Etapas
1. Criar ambiente virtual Python.
2. Configurar Flask e PostgreSQL.
3. Criar modelos Category e Place.
4. Configurar migrations.
5. Implementar CRUD de categorias.
6. Implementar CRUD de pontos turísticos.
7. Criar página inicial.
8. Criar listagem e detalhes.
9. Implementar upload de imagens.
10. Melhorar interface com Bootstrap.

**Resultado esperado:** um catálogo turístico funcional de São Luís.

---

# V2 — Guia SLZ Interativo

**Objetivo:** transformar o catálogo em uma plataforma interativa, permitindo que turistas criem contas, avaliem locais e salvem favoritos.

### Novas funcionalidades

#### 1. Sistema de usuários
- Cadastro.
- Login e logout.
- Perfil do usuário.
- Edição de dados pessoais.
- Alteração de senha.

#### 2. Avaliações
- Avaliação de 1 a 5 estrelas.
- Comentários.
- Listagem de avaliações.
- Média das avaliações.

#### 3. Favoritos
- Salvar pontos turísticos.
- Remover favoritos.
- Página de locais favoritos.

#### 4. Pesquisa e filtros
- Pesquisa por nome.
- Filtro por categoria.
- Filtro por bairro.
- Ordenação por avaliação.
- Paginação.

#### 5. Informações complementares
- Bairro.
- Telefone ou contato público.
- Site oficial.
- Instagram.
- Acessibilidade.

### Novas tabelas

#### `users`
- id
- name
- email
- password_hash
- created_at

#### `reviews`
- id
- user_id
- place_id
- rating
- comment
- created_at

#### `favorites`
- id
- user_id
- place_id

### Dependências adicionais

```bash
pip install flask-login
pip install flask-bcrypt
pip install email-validator
```

### Novos conhecimentos
- Relacionamentos 1:N e N:N.
- Autenticação e autorização.
- Hash de senhas.
- Consultas SQL com JOIN.
- Agregações AVG e COUNT.
- Validação de formulários.
- Paginação.

### Etapas
1. Criar modelo User.
2. Implementar cadastro e autenticação.
3. Implementar controle de sessão.
4. Criar sistema de avaliações.
5. Criar sistema de favoritos.
6. Desenvolver filtros e pesquisa.
7. Implementar paginação.
8. Criar página de perfil.

**Resultado esperado:** turistas podem criar contas, avaliar lugares e salvar atrações favoritas.

---

# V3 — Guia SLZ Personalizado

**Objetivo:** permitir que turistas montem seus próprios roteiros e explorem São Luís por meio de mapas e eventos.

### Novas funcionalidades

#### 1. Roteiros turísticos
- Criar roteiros personalizados.
- Adicionar pontos turísticos.
- Remover locais.
- Reordenar visitas.
- Definir datas.
- Definir duração estimada.
- Salvar roteiros.

**Exemplo:** roteiro de um dia pelo Centro Histórico.

#### 2. Mapa interativo
- Exibir pontos turísticos no mapa.
- Mostrar localização dos estabelecimentos.
- Visualizar pontos próximos.
- Abrir detalhes dos locais pelo mapa.

#### 3. Eventos culturais
- Cadastro de eventos.
- Data e horário.
- Localização.
- Descrição.
- Preço ou entrada gratuita.
- Filtro por data e categoria.

**Exemplos:**
- Festas juninas.
- Apresentações de bumba meu boi.
- Eventos culturais.
- Exposições.
- Shows.

#### 4. Guia por regiões
- Organização por bairros.
- Organização por regiões.
- Descoberta de atrações próximas.

### Novas tabelas

#### `itineraries`
- id
- user_id
- title
- description
- start_date
- created_at

#### `itinerary_places`
- id
- itinerary_id
- place_id
- visit_order
- estimated_duration

#### `events`
- id
- title
- description
- location
- start_date
- end_date
- category_id

### Dependências adicionais

```bash
pip install geopy
```

### Serviços externos
- Leaflet.
- OpenStreetMap.
- Nominatim.

### Etapas
1. Criar modelos de roteiros.
2. Implementar CRUD de roteiros.
3. Criar relacionamento entre roteiros e locais.
4. Implementar ordenação dos pontos.
5. Adicionar latitude e longitude aos locais.
6. Integrar mapa interativo.
7. Implementar cadastro de eventos.
8. Criar filtros de eventos e regiões.

**Resultado esperado:** turistas conseguem montar seus próprios roteiros, visualizar atrações no mapa e descobrir eventos na cidade.

---

# V4 — Guia SLZ Inteligente

**Objetivo:** transformar o guia em uma plataforma inteligente, com recomendações personalizadas, assistente turístico e notificações.

### Novas funcionalidades

#### 1. Recomendações personalizadas

O sistema recomenda lugares com base em:
- Categorias favoritas.
- Avaliações anteriores.
- Locais salvos.
- Histórico de interação.
- Preferências do usuário.

#### 2. Assistente turístico

Interface de perguntas e respostas.

**Exemplos:**
- O que fazer em São Luís em um dia?
- Quais museus posso visitar?
- Onde encontrar atrações culturais?
- Quais lugares são interessantes para visitar com crianças?

Integração opcional com API de inteligência artificial.

#### 3. Notificações
- Lembretes de eventos.
- Atualizações de roteiros.
- Novos locais cadastrados.
- Mudanças nas informações dos estabelecimentos.

#### 4. Denúncias e moderação
- Denunciar informações incorretas.
- Denunciar comentários.
- Aprovar ou rejeitar avaliações.
- Moderar conteúdo dos usuários.

#### 5. Dashboard administrativo
- Total de usuários.
- Locais mais visualizados.
- Locais mais avaliados.
- Categorias mais populares.
- Roteiros mais criados.
- Evolução dos cadastros.

### Novas tabelas

#### `user_preferences`
- id
- user_id
- category_id
- preference_level

#### `reports`
- id
- user_id
- review_id
- reason
- status
- created_at

#### `notifications`
- id
- user_id
- title
- message
- read
- created_at

#### `place_views`
- id
- user_id
- place_id
- viewed_at

### Dependências adicionais

```bash
pip install flask-mail
pip install celery
pip install redis
pip install flask-limiter
pip install requests
```

### Serviços externos
- API de inteligência artificial.
- Serviço de e-mail.
- Redis.
- Serviço de tarefas assíncronas.
- API de mapas.

### Etapas
1. Criar sistema de preferências.
2. Registrar interações dos usuários.
3. Desenvolver mecanismo de recomendação.
4. Integrar assistente com API de IA.
5. Criar sistema de notificações.
6. Implementar denúncias e moderação.
7. Desenvolver dashboard administrativo.
8. Implementar cache e tarefas assíncronas.

**Resultado esperado:** uma plataforma que conhece as preferências do visitante e ajuda a descobrir experiências relevantes.

---

# V5 — Guia SLZ Marketplace

**Objetivo:** transformar o Guia SLZ em uma plataforma comercial que conecta turistas a empresas e profissionais do setor turístico.

### Novas funcionalidades

#### 1. Cadastro de parceiros

Tipos de parceiros:
- Restaurantes.
- Hotéis.
- Agências de turismo.
- Guias turísticos.
- Empresas de transporte.
- Organizadores de passeios.

#### 2. Painel do parceiro
- Editar estabelecimento.
- Cadastrar serviços.
- Cadastrar passeios.
- Gerenciar disponibilidade.
- Consultar reservas.
- Acompanhar avaliações.

#### 3. Sistema de reservas
- Consultar passeios disponíveis.
- Escolher data.
- Selecionar quantidade de participantes.
- Solicitar reserva.
- Consultar status.
- Cancelar conforme regras.

#### 4. Sistema de pagamentos
- Integração com gateway.
- Registro de transações.
- Controle de pagamentos aprovados.
- Reembolsos conforme regras do serviço.

#### 5. Avaliações de parceiros
- Avaliações de estabelecimentos.
- Avaliações de passeios.
- Avaliações de guias.
- Respostas dos parceiros.

### Novas tabelas

#### `partners`
- id
- user_id
- business_name
- description
- document_number
- status

#### `services`
- id
- partner_id
- title
- description
- price
- status

#### `reservations`
- id
- user_id
- service_id
- reservation_date
- participants
- total_price
- status

#### `payments`
- id
- reservation_id
- amount
- payment_method
- transaction_id
- status

### Dependências adicionais

```bash
pip install stripe
pip install flask-cors
pip install gunicorn
```

### Infraestrutura adicional
- Gateway de pagamento.
- Armazenamento de imagens.
- Docker.
- Nginx.
- Hospedagem.
- Monitoramento e logs.

### Etapas
1. Criar sistema de parceiros.
2. Implementar aprovação de estabelecimentos.
3. Criar painel dos parceiros.
4. Desenvolver cadastro de serviços.
5. Implementar disponibilidade.
6. Criar fluxo de reservas.
7. Integrar pagamentos em ambiente de testes.
8. Implementar cancelamentos e reembolsos.
9. Criar avaliações de parceiros.
10. Preparar infraestrutura de produção.

**Resultado esperado:** uma plataforma que conecta turistas a serviços e experiências locais, permitindo reservas e pagamentos.

---

## 6. Comparativo das versões

| Funcionalidade | V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|---|
| CRUD de locais | Sim | Sim | Sim | Sim | Sim |
| Categorias | Sim | Sim | Sim | Sim | Sim |
| Autenticação | Não | Sim | Sim | Sim | Sim |
| Avaliações | Não | Sim | Sim | Sim | Sim |
| Favoritos | Não | Sim | Sim | Sim | Sim |
| Roteiros | Não | Não | Sim | Sim | Sim |
| Mapas | Não | Não | Sim | Sim | Sim |
| Eventos | Não | Não | Sim | Sim | Sim |
| Recomendações | Não | Não | Não | Sim | Sim |
| Assistente IA | Não | Não | Não | Sim | Sim |
| Parceiros | Não | Não | Não | Não | Sim |
| Reservas | Não | Não | Não | Não | Sim |
| Pagamentos | Não | Não | Não | Não | Sim |

---

## 7. Arquitetura recomendada

A recomendação é utilizar uma arquitetura de **monólito modular com Flask Blueprints**.

Não é necessário começar com microsserviços.

### Estrutura de pastas

```text
guia-slz/
│
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── place.py
│   │   ├── category.py
│   │   ├── review.py
│   │   ├── favorite.py
│   │   ├── itinerary.py
│   │   ├── event.py
│   │   ├── partner.py
│   │   └── reservation.py
│   │
│   ├── blueprints/
│   │   ├── main/
│   │   ├── auth/
│   │   ├── places/
│   │   ├── reviews/
│   │   ├── favorites/
│   │   ├── itineraries/
│   │   ├── events/
│   │   ├── partners/
│   │   ├── reservations/
│   │   └── admin/
│   │
│   ├── services/
│   │   ├── recommendation.py
│   │   ├── maps.py
│   │   ├── notification.py
│   │   └── payment.py
│   │
│   ├── templates/
│   └── static/
│
├── migrations/
├── tests/
```

---

**Projeto:** Guia SLZ — Guia Turístico de São Luís do Maranhão

**Stack principal:** Python + Flask + PostgreSQL + SQLAlchemy + Bootstrap 5.

**Estratégia de desenvolvimento:** evolução incremental em cinco versões, começando pelo MVP e adicionando funcionalidades conforme a maturidade do projeto.
