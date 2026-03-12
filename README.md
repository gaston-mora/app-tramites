# Sistema de Certificado de Domicilio

Monorepo con:

- `apps/web`: Next.js App Router
- `apps/api`: FastAPI + SQLAlchemy + Alembic

## Desarrollo

### Frontend

```bash
npm install
npm run dev:web
```

### Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ./apps/api
alembic -c apps/api/alembic.ini upgrade head
uvicorn app.main:app --app-dir apps/api --reload
```

### Tipos OpenAPI

Con la API corriendo en `http://127.0.0.1:8000`:

```bash
npm run generate:types
```

## Docker

Para levantar toda la stack con Docker:

```bash
docker compose up --build
```

Servicios expuestos:

- `web`: `http://127.0.0.1:3000`
- `api`: `http://127.0.0.1:8000`

La base `postgres` queda accesible solo dentro de la red interna de Docker Compose para evitar choques con un Postgres local ya corriendo en tu máquina.

Comandos útiles:

```bash
npm run docker:up
npm run docker:down
npm run docker:logs
```

Runbook operativo:

- [docs/mantenimiento-automatizacion.md](/Users/gaston/Desktop/Clases/playground/docs/mantenimiento-automatizacion.md)
