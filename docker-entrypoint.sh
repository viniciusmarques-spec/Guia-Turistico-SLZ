#!/bin/sh
set -e

# Aguarda o PostgreSQL ficar disponível quando DATABASE_URL apontar para postgres
if echo "${DATABASE_URL:-}" | grep -q "^postgres"; then
  echo "⏳ Aguardando PostgreSQL..."
  python - <<'PY'
import os, sys, time
import psycopg2

url = os.environ["DATABASE_URL"]
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql://", 1)

for attempt in range(30):
    try:
        conn = psycopg2.connect(url)
        conn.close()
        print("✅ PostgreSQL conectado!")
        sys.exit(0)
    except Exception as exc:
        print(f"   Tentativa {attempt + 1}/30: {exc}")
        time.sleep(1)

print("❌ Não foi possível conectar ao PostgreSQL.", file=sys.stderr)
sys.exit(1)
PY
fi

# Garante permissões e pastas necessárias
mkdir -p /app/instance /app/app/static/uploads

# Aplica migrations (Alembic / Flask-Migrate)
echo " Aplicando migrations do banco..."
flask --app run.py db upgrade

# Popula dados iniciais se RUN_SEED=true
if [ "${RUN_SEED:-false}" = "true" ]; then
  echo " Executando seed inicial..."
  flask --app run.py seed
fi

echo "🚀 Iniciando Guia SLZ..."
exec "$@"
