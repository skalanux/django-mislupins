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

En el servidor de Dokploy, entrar al directorio donde Dokploy guarda el compose (la ruta exacta la muestra la app; suele ser `/etc/dokploy/compose/<app>/code`):

```sh
cd /etc/dokploy/compose/<app>/code
mkdir -p ../files/covers ../files/backups
```

Dokploy conserva `../files` entre deployments. **No uses rutas absolutas** para el bind mount de tapas: se limpian al redeployar.

Subir las tapas y el dump:

```sh
scp data/backups/covers.tar.gz usuario@servidor:/tmp/
scp data/backups/mislupins_legacy-data.dump usuario@servidor:/tmp/
```

Extraer las tapas:

```sh
ssh usuario@servidor
cd /etc/dokploy/compose/<app>/code
tar xzf /tmp/covers.tar.gz -C ../files/covers
chmod -R a+rX ../files/covers
mv /tmp/mislupins_legacy-data.dump ../files/backups/
```

## 2. Crear la aplicación en Dokploy

1. Crear un proyecto `mislupins`.
2. Agregar una aplicación **Docker Compose**.
3. Provider: GitHub, repo `skalanux/django-mislupins`, branch `main`.
4. Compose path: `compose.prod.yml`.
5. Cargar las variables de `.env.production.example` en la pestaña Environment, con valores reales:
   - `DJANGO_SECRET_KEY`
   - `DJANGO_ALLOWED_HOSTS=tu-dominio.com` (el compose agrega `127.0.0.1` para el healthcheck)
   - `CSRF_TRUSTED_ORIGINS=https://tu-dominio.com`
   - `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` (URL-safe)
   - `COVERS_PATH=../files/covers`
   - variables SMTP
6. Agregar un dominio al servicio `web`, puerto `8000`, con HTTPS. Hacerlo **después** de que el DNS apunte al servidor.
7. Usar **Preview Compose** en Dokploy y verificar que aparezcan:
   - labels `traefik.*`
   - la red `dokploy-network` en `web`
8. Redeployar después de agregar o cambiar el dominio. En Compose, Dokploy usa labels de Traefik y los cambios de dominio no se aplican hasta el redeploy.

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
cat ../files/backups/mislupins_legacy-data.dump | \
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
  < ../files/backups/mislupins_legacy-full.dump
docker compose -f compose.prod.yml start web
```

Probar primero en una base de staging. El dump data-only es la vía recomendada para Dokploy.

## 5. Tapas

El compose monta:

```text
${COVERS_PATH:-../files/covers} → /app/static/covers (ro)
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
BACKUP_DIR=../files/backups \
COVERS_PATH=../files/covers \
./scripts/backup.sh
```

Cron sugerido:

```cron
0 3 * * * cd /etc/dokploy/compose/<app>/code && COMPOSE_FILE=compose.prod.yml BACKUP_DIR=../files/backups COVERS_PATH=../files/covers ./scripts/backup.sh >> /var/log/mislupins-backup.log 2>&1
```

Guardar una copia fuera del servidor (S3, Backblaze, otra máquina). Probar la restauración al menos una vez.

## 10. Troubleshooting

### Mi colección devuelve 500

Si el traceback de `web` dice `Missing staticfiles manifest entry for 'covers/...'`, faltan tapas o no se corrió `collectstatic` después de restaurarlas:

```sh
docker compose -f compose.prod.yml exec web sh -c \
  'ls /app/static/covers | wc -l; ls /app/staticfiles/covers | wc -l'
```

Deberían ser **422** en ambos casos. Si no:

```sh
cd /etc/dokploy/compose/<app>/code
tar xzf /tmp/covers.tar.gz -C ../files/covers
docker compose -f compose.prod.yml exec web \
  uv run --no-sync python manage.py collectstatic --noinput
```

La app ya tiene un fallback a `static/img/sintapa.gif` si una tapa falta en el manifest, así que una tapa suelta no debería tirar 500. Si el traceback es de base de datos, revisar migraciones y conteos del restore.

El aviso de Gunicorn `WSGI app sent body bytes on a no-body response (method=HEAD status=404)` es benigno: un `HEAD` recibió un 404 (por ejemplo, una tapa faltante o un `favicon`). No causa el 500; sirve para encontrar la ruta que está faltando.

### No se genera el certificado

No hace falta nginx: Dokploy/Traefik maneja el certificado. Revisar en este orden:

1. **DNS primero**: `dig +short tu-dominio.com` tiene que devolver la IP del servidor. Si agregaste el dominio en Dokploy antes del DNS, borralo y recrealo, o reiniciá Traefik.
2. **Dominio en el servicio correcto**: servicio `web`, puerto `8000`, HTTPS activo. Después de cualquier cambio de dominio, redeployá.
3. **Puertos 80/443**: deben estar libres y abiertos en el firewall. Si hay otro Nginx/Apache en el host ocupando 80/443, Traefik no puede completar el challenge.
4. **Logs de Traefik**:
   ```sh
   docker logs dokploy-traefik 2>&1 | grep -i -E 'acme|certificate|error|domain'
   ```
5. **Labels del contenedor**:
   ```sh
   docker inspect <container-web> --format '{{json .Config.Labels}}' | grep traefik
   ```
   Si no hay labels `traefik.*`, Dokploy no aplicó el dominio: redeployá.
6. **Red**: el contenedor debe estar en `dokploy-network`:
   ```sh
   docker inspect <container-web> --format '{{json .NetworkSettings.Networks}}'
   ```
7. **Healthcheck**: si el contenedor está unhealthy, Dokploy no rutea el dominio. El compose agrega `127.0.0.1` a `DJANGO_ALLOWED_HOSTS` para que el healthcheck interno funcione. Si sigue fallando, revisá `docker inspect <container-web> --format '{{json .State.Health}}'`; para aislar el problema, quitá temporalmente el healthcheck del compose y redeployá.
8. **Cloudflare/proxy**: si el dominio está proxied, probá primero en modo DNS-only. Un proxy con SSL estricto o un redirect previo puede romper el HTTP-01 challenge.
9. **CAA/DNSSEC**: verificá que no haya un registro CAA que bloquee Let's Encrypt.

El `SECURE_SSL_REDIRECT` de Django no bloquea el challenge de Traefik; el healthcheck interno está exento en `/health/`.

| Síntoma | Causa / solución |
|---|---|
| `DisallowedHost` | Agregar el dominio a `DJANGO_ALLOWED_HOSTS` (el compose agrega `127.0.0.1`). |
| `CSRF verification failed` | `CSRF_TRUSTED_ORIGINS=https://tu-dominio.com`. |
| Healthcheck falla con 301 | `SECURE_SSL_REDIRECT` redirige el healthcheck; la app ya tiene `SECURE_REDIRECT_EXEMPT` para `/health/`. |
| 502 Bad Gateway | Ver `docker compose logs web`; revisar DB y migraciones. |
| Imágenes 404 | `COVERS_PATH` vacío o mal montado; revisar `../files/covers` y correr `collectstatic`. |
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
