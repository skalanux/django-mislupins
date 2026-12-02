# Runbook de despliegue en Dokploy

## Arquitectura

Dos servicios:

- `web`: Django + Gunicorn + WhiteNoise, puerto interno `8000`.
- `db`: PostgreSQL 17, sin puerto público.

Dokploy/Traefik termina TLS y enruta el dominio al puerto `8000` de `web`.

## Archivos

| Archivo | Uso |
|---|---|
| `compose.prod.yml` | Compose para Dokploy |
| `.env.production.example` | Variables de entorno de referencia |
| `Dockerfile` | Imagen de producción |
| `scripts/backup.sh` | Backup manual/cron de base y tapas |
| `data/backups/mislupins_legacy-data.dump` | Datos de la app para importar (recomendado) |
| `data/backups/mislupins_legacy-full.dump` | Backup completo de la base |
| `data/backups/mislupins_legacy-full.sql.gz` | Mismo backup en SQL plano comprimido |
| `data/backups/covers.tar.gz` | Las 421 tapas + `sintapa.gif` |
| `data/backups/SHA256SUMS` | Checksums |

Los backups y las tapas **no se versionan** en Git.

## 1. Preparar el servidor

En el servidor de Dokploy:

```sh
sudo mkdir -p /opt/mislupins/covers /opt/mislupins/backups
```

Subir las tapas y el dump:

```sh
scp data/backups/covers.tar.gz usuario@servidor:/tmp/
scp data/backups/mislupins_legacy-data.dump usuario@servidor:/tmp/
```

Extraer las tapas:

```sh
ssh usuario@servidor
sudo tar xzf /tmp/covers.tar.gz -C /opt/mislupins/covers
sudo chmod -R a+rX /opt/mislupins/covers
sudo mv /tmp/mislupins_legacy-data.dump /opt/mislupins/backups/
```

## 2. Crear la aplicación en Dokploy

1. Crear un proyecto `mislupins`.
2. Agregar una aplicación **Docker Compose**.
3. Provider: GitHub, repo `skalanux/django-mislupins`, branch `main`.
4. Compose path: `compose.prod.yml`.
5. Cargar las variables de `.env.production.example` en la pestaña Environment, con valores reales:
   - `DJANGO_SECRET_KEY`
   - `DJANGO_ALLOWED_HOSTS=tu-dominio.com,127.0.0.1`
   - `CSRF_TRUSTED_ORIGINS=https://tu-dominio.com`
   - `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` (URL-safe)
   - `COVERS_PATH=/opt/mislupins/covers`
   - variables SMTP
6. Agregar un dominio al servicio `web`, puerto `8000`, con HTTPS.

## 3. Primer deploy

Dokploy construye la imagen y levanta `db` y `web`. Al arrancar, `web` ejecuta:

1. `manage.py migrate`
2. `manage.py collectstatic`
3. Gunicorn en `0.0.0.0:8000`

La primera vez la base queda vacía y el sitio arranca sin datos. Es esperado.

Verificar que el contenedor esté sano:

```sh
docker compose -f compose.prod.yml ps
docker compose -f compose.prod.yml logs -f web
```

## 4. Importar la base

El dump recomendado es **data-only** y se restaura **después** de que las migraciones crearon el esquema.

Desde el directorio del compose en el servidor (o la terminal de Dokploy):

```sh
cat /opt/mislupins/backups/mislupins_legacy-data.dump | \
  docker compose -f compose.prod.yml exec -T db sh -c \
  'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
    --data-only --no-owner --no-privileges --disable-triggers'
```

Verificar:

```sh
docker compose -f compose.prod.yml exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "
    SELECT
      (SELECT count(*) FROM catalog_issue) AS issues,
      (SELECT count(*) FROM accounts_collector) AS collectors,
      (SELECT count(*) FROM collection_collectionitem) AS items;"'
```

Esperado:

| Métrica | Valor |
|---|---:|
| Números | 499 |
| Coleccionistas | 24 |
| Tenencias | 5.609 |

### Alternativa: backup completo

El dump completo sirve para una base vacía o recuperación ante desastre. No lo restaures sobre una base ya migrada con tablas: los `CREATE TABLE` van a fallar. Para una restauración completa:

```sh
docker compose -f compose.prod.yml stop web
# Crear una base vacía nueva (o recrear la actual) y restaurar antes de arrancar web.
docker compose -f compose.prod.yml exec -T db sh -c \
  'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
    --no-owner --no-privileges --clean --if-exists' \
  < /opt/mislupins/backups/mislupins_legacy-full.dump
docker compose -f compose.prod.yml start web
```

Probar primero en una base de staging. El dump data-only es la vía recomendada para Dokploy.

## 5. Tapas

El compose monta:

```text
${COVERS_PATH:-./static/covers} → /app/static/covers (ro)
```

Si las tapas se extrajeron después del arranque:

```sh
docker compose -f compose.prod.yml exec web \
  uv run --no-sync python manage.py collectstatic --noinput
```

Verificar una tapa:

```sh
curl -I https://tu-dominio.com/static/covers/205.gif
```

## 6. Primer admin y seguridad

Crear un superusuario:

```sh
docker compose -f compose.prod.yml exec web \
  uv run --no-sync python manage.py createsuperuser
```

Cambiar la contraseña del usuario legacy de prueba:

```sh
docker compose -f compose.prod.yml exec web \
  uv run --no-sync python manage.py changepassword colec1
```

Verificar la configuración de producción:

```sh
docker compose -f compose.prod.yml exec web \
  uv run --no-sync python manage.py check --deploy
```

## 7. Verificación funcional

```sh
curl -fsS https://tu-dominio.com/health/
```

Debe devolver `{"status": "ok"}`.

Luego, en el navegador:

1. Login con un usuario migrado.
2. Abrir **Mi colección**: la matriz y el panel de detalle.
3. Buscar un planito y una historieta.
4. Abrir un número y verificar tapas, planitos e historietas.
5. Probar el admin.

## 8. Actualizaciones

```sh
git push origin main
```

En Dokploy, redeploy de la aplicación. El arranque vuelve a correr migraciones y `collectstatic`. Hay una interrupción breve mientras se reemplaza el contenedor.

Si una migración falla, revisar:

```sh
docker compose -f compose.prod.yml logs web
```

## 9. Backups

Manual:

```sh
COMPOSE_FILE=compose.prod.yml \
BACKUP_DIR=/opt/mislupins/backups \
COVERS_PATH=/opt/mislupins/covers \
./scripts/backup.sh
```

Cron sugerido:

```cron
0 3 * * * cd /opt/mislupins/app && COMPOSE_FILE=compose.prod.yml BACKUP_DIR=/opt/mislupins/backups COVERS_PATH=/opt/mislupins/covers ./scripts/backup.sh >> /var/log/mislupins-backup.log 2>&1
```

Guardar una copia fuera del servidor (S3, Backblaze, otra máquina). Probar la restauración al menos una vez.

## 10. Troubleshooting

| Síntoma | Causa / solución |
|---|---|
| `DisallowedHost` | Agregar el dominio y `127.0.0.1` a `DJANGO_ALLOWED_HOSTS`. |
| `CSRF verification failed` | `CSRF_TRUSTED_ORIGINS=https://tu-dominio.com`. |
| Healthcheck falla con 301 | `SECURE_SSL_REDIRECT` redirige el healthcheck; la app ya tiene `SECURE_REDIRECT_EXEMPT` para `/health/`. |
| 502 Bad Gateway | Ver `docker compose logs web`; revisar DB y migraciones. |
| Imágenes 404 | `COVERS_PATH` vacío o mal montado; revisar y correr `collectstatic`. |
| `password authentication failed` para la DB | La contraseña debe ser URL-safe; revisar `POSTGRES_PASSWORD` y `DATABASE_URL`. |
| Emails no salen | Revisar SMTP; probar reset de contraseña y logs. |
| `pg_restore` con errores | Restaurar en staging; usar data-only después de migrar; `--disable-triggers`. |

## 11. Seguridad

- No commitear `.env.production` ni `data/backups/`: contienen emails, hashes de contraseñas y datos personales.
- Usar una `DJANGO_SECRET_KEY` larga y única.
- Usar una contraseña de Postgres larga y URL-safe.
- Mantener TLS y HSTS activos.
- Cambiar `colec1/test` y cualquier cuenta legacy débil.
- Restringir el acceso SSH y el panel de Dokploy.
- Guardar los backups cifrados o en almacenamiento privado.
