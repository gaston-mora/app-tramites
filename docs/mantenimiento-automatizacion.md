# Mantenimiento y Automatización

## Objetivo

Este documento define las tareas operativas del sistema para poder automatizarlas sin depender de pasos manuales ambiguos. Está orientado al entorno dockerizado del proyecto.

## Alcance

La stack actual está compuesta por:

- `web`: Next.js
- `api`: FastAPI
- `db`: PostgreSQL
- `storage_data`: volumen con documentación subida y certificados generados

## Principios operativos

- La API aplica migraciones automáticamente al iniciar el contenedor.
- La base de datos no se expone al host por diseño.
- Los archivos de negocio no viven en el repositorio: viven en el volumen `storage_data`.
- La `APP_SECRET_KEY` debe mantenerse estable entre reinicios y despliegues para no invalidar sesiones.

## Comandos base

### Levantar la stack

```bash
docker compose up -d --build
```

O desde `package.json`:

```bash
npm run docker:up -- -d
```

### Apagar la stack

```bash
docker compose down
```

### Ver estado

```bash
docker compose ps
```

### Ver logs

```bash
docker compose logs -f
docker compose logs -f api
docker compose logs -f web
docker compose logs -f db
```

### Reiniciar un servicio

```bash
docker compose restart api
docker compose restart web
```

## Puntos de control

### Healthchecks

- API: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- Web: [http://127.0.0.1:3000](http://127.0.0.1:3000)

### Comprobación rápida

```bash
curl -fsS http://127.0.0.1:8000/health
curl -I http://127.0.0.1:3000
docker compose ps
```

## Variables críticas

Las variables más sensibles para mantenimiento son:

- `APP_SECRET_KEY`: debe definirse de forma persistente por entorno.
- `DATABASE_URL`: en Docker debe apuntar a `db`.
- `APP_STORAGE_ROOT`: dentro del contenedor API debe ser `/app/storage`.
- `APP_CORS_ORIGINS`: debe incluir el host público real del frontend.
- `APP_SESSION_COOKIE_NAME`: conviene mantenerlo estable.

## Runbooks

### 1. Arranque limpio

Usar cuando el entorno está apagado o después de cambios de imagen.

```bash
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1:8000/health
```

### 2. Aplicar migraciones manualmente

La API ya las ejecuta al iniciar, pero este comando sirve para automatizaciones explícitas o validación manual.

```bash
docker compose exec api alembic -c apps/api/alembic.ini upgrade head
```

### 3. Regenerar tipos TypeScript desde OpenAPI

Ejecutar desde el host, con la API levantada en `127.0.0.1:8000`.

```bash
npm run generate:types
```

### 4. Validación técnica mínima

```bash
npm run lint:web
npm run typecheck:web
. .venv/bin/activate && pytest apps/api/tests
```

### 5. Backup de base de datos

```bash
mkdir -p backups
docker compose exec -T db pg_dump -U postgres -d certificado_domicilio > "backups/db_$(date +%F_%H%M%S).sql"
```

### 6. Backup de storage

Esto respalda documentos subidos y certificados PDF.

```bash
mkdir -p backups
docker compose exec -T api sh -lc 'cd /app/storage && tar czf - .' > "backups/storage_$(date +%F_%H%M%S).tar.gz"
```

### 7. Restore de base de datos

Detener la API antes de restaurar para evitar escrituras concurrentes.

```bash
docker compose stop api
cat backups/db_YYYY-MM-DD_HHMMSS.sql | docker compose exec -T db psql -U postgres -d certificado_domicilio
docker compose start api
```

### 8. Restore de storage

```bash
docker compose stop api
cat backups/storage_YYYY-MM-DD_HHMMSS.tar.gz | docker compose exec -T api sh -lc 'mkdir -p /app/storage && tar xzf - -C /app/storage'
docker compose start api
```

### 9. Limpieza operativa

```bash
docker compose down
docker image prune -f
docker volume ls
```

No borrar volúmenes si no existe backup confirmado.

## Automatizaciones recomendadas

### Healthcheck periódico

Frecuencia sugerida: cada 5 minutos.

Objetivo:

- verificar que `web` responda
- verificar que `api` responda `/health`
- alertar si algún servicio no está `healthy` o `running`

Comandos:

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:3000 >/dev/null
docker compose ps
```

### Backup diario

Frecuencia sugerida: diaria.

Objetivo:

- generar dump de PostgreSQL
- generar backup de `storage_data`
- retener una política de archivos, por ejemplo 7 o 14 días

Comandos:

```bash
mkdir -p backups
docker compose exec -T db pg_dump -U postgres -d certificado_domicilio > "backups/db_$(date +%F_%H%M%S).sql"
docker compose exec -T api sh -lc 'cd /app/storage && tar czf - .' > "backups/storage_$(date +%F_%H%M%S).tar.gz"
find backups -type f -mtime +14 -delete
```

### Smoke test post-despliegue

Frecuencia sugerida: en cada deploy.

Objetivo:

- confirmar arranque de contenedores
- confirmar migraciones
- confirmar disponibilidad externa básica

Secuencia:

```bash
docker compose up -d --build
curl -fsS http://127.0.0.1:8000/health
curl -I http://127.0.0.1:3000
```

### Validación de contrato API

Frecuencia sugerida: cuando cambia el backend.

Objetivo:

- regenerar tipos
- detectar drift entre OpenAPI y frontend

Comandos:

```bash
npm run generate:types
npm run typecheck:web
```

## Checklist de mantenimiento

### Diario

- revisar `docker compose ps`
- revisar `docker compose logs --tail=200 api`
- verificar `/health`

### Semanal

- generar backup manual si no existe automatización
- revisar crecimiento de `storage_data`
- revisar errores repetidos en logs

### Mensual

- probar restore en entorno no productivo
- revisar `APP_SECRET_KEY`, CORS y dominios activos
- revisar espacio en disco e imágenes Docker antiguas

## Riesgos conocidos

- Si cambia `APP_SECRET_KEY`, las sesiones activas dejan de ser válidas.
- Si se pierde `storage_data`, se pierden adjuntos y certificados.
- Si se restaura base sin restaurar `storage_data`, pueden quedar referencias a archivos inexistentes.
- La generación de tipos depende de que la API esté accesible en `127.0.0.1:8000` desde el host.

## Sugerencia de implementación de automatización

Orden recomendado para una automatización simple:

1. `docker compose up -d --build`
2. esperar health de `api`
3. verificar `web`
4. ejecutar smoke test
5. ejecutar backup según ventana definida
6. conservar logs y artefactos de backup

Si más adelante querés, el siguiente paso natural es convertir este documento en scripts concretos de `ops/` o en workflows de CI.
