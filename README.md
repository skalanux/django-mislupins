# Mis Lupins · Django

Reescritura de [Mis Lupins](https://github.com/skalanux/mislupin) con Django, HTMX, Alpine.js y PostgreSQL.

La aplicación original era un monolito PHP con MySQL. Esta versión mantiene la idea —catálogo de la revista Lúpin, búsqueda de planitos e historietas, colección personal y canjes entre lupinautas— pero con un modelo de datos limpio, autenticación moderna y una interfaz server-rendered.

## Estado

Base funcional en construcción:

- Django 6.1 con vistas server-rendered y plantillas.
- HTMX para búsquedas y para el toggle de la colección.
- Alpine.js para menú móvil e interacciones locales.
- Tailwind CSS 4 con build propio (sin CDN).
- PostgreSQL 17 en Docker.
- Usuario custom `Collector`, registro con aprobación y reset de contraseña.
- Colección con matriz histórica 1966–2007, panel de detalle y estadísticas.
- Catálogo de 499 números con tapas, planitos e historietas (datos demo).
- Admin de Django para aprobar usuarios y editar el catálogo.
- Comando `import_legacy` idempotente, con dry-run, para migrar la base MySQL original.

Falta ejecutar la importación real y construir el módulo de canjes y perfiles.

## Stack

| Pieza | Versión |
|---|---|
| Python | 3.12 |
| Django | 6.1 |
| PostgreSQL | 17 |
| Tailwind CSS | 4 |
| HTMX | 2 |
| Alpine.js | 3 |
| Gestor Python | uv |
| Assets | npm + esbuild |

## Requisitos

- Python 3.12 (uv lo instala si hace falta).
- Docker con Compose.
- Node.js 22+ y npm.

## Puesta en marcha

```sh
cp .env.example .env
# editá .env y generá una DJANGO_SECRET_KEY propia
make setup
make dev
```

`make setup` hace todo: sincroniza Python, instala Node, levanta Postgres y Mailpit, migra, carga datos demo y compila assets.

La app queda en <http://127.0.0.1:8001/>.

Si preferís hacerlo a mano:

```sh
uv sync
npm install
npm run build
docker compose up -d --wait db mailpit
uv run python manage.py migrate
uv run python manage.py seed_demo
uv run python manage.py runserver 8001
```

### Usuarios demo

| Usuario | Contraseña | Rol |
|---|---|---|
| `colec1` | `test` | staff/superusuario, con colección cargada |
| `colec2` | `test2` | coleccionista común, con otra colección |

Los crea `seed_demo`; no los uses en producción.

### Servicios

- App: <http://127.0.0.1:8001/>
- Admin: <http://127.0.0.1:8001/admin/>
- Mailpit: <http://127.0.0.1:8026/>
- PostgreSQL: `127.0.0.1:5433` (para no chocar con otros Postgres locales)

## Comandos

```sh
make dev       # runserver en 8001
make test      # pytest
make lint      # ruff check
make format    # ruff format
make assets    # compila Tailwind + JS
make seed      # carga datos demo
make migrate   # aplica migraciones
make check     # django check
make etl ARGS="--mysql-url mysql://... [--commit]"  # import legacy
```

También podés usar `uv run python manage.py ...` directamente.

## Estructura

```text
.
├── apps/
│   ├── accounts/      # Collector, login, registro, aprobación
│   ├── catalog/       # Issue, Character, Comic, Schematic
│   ├── collection/    # CollectionItem, grilla, toggle, estadísticas
│   └── core/          # home, health, decoradores compartidos
├── assets/            # fuentes de Tailwind y JS
├── config/
│   ├── settings/      # base, dev, prod
│   ├── urls.py
│   └── wsgi.py
├── docs/              # decisiones y roadmap
├── templates/         # plantillas y partials HTMX
├── static/            # assets compilados, logo y tapas
├── tests/             # pytest + pytest-django
├── compose.yml        # Postgres + Mailpit para desarrollo
├── Dockerfile         # imagen de producción
└── pyproject.toml
```

## Cómo funciona la colección

Los números **faltantes no se guardan**: se derivan de la ausencia de fila en `collection_items`. Cada fila representa un número que el coleccionista tiene, con estado `owned` (existente) o `duplicated` (repetida).

El toggle de HTMX recorre los tres estados en orden:

```text
sin fila (faltante) → owned (existente) → duplicated (repetida) → sin fila
```

La respuesta actualiza la celda y, mediante `hx-swap-oob`, las estadísticas de la página.

## Migración legacy

El plan completo está en [`docs/legacy-migration.md`](docs/legacy-migration.md). Resumen de los datos reales:

- 24 coleccionistas, 5.609 tenencias, 497 filas de catálogo (faltan 220 y 245), 3.566 historietas, 3.678 planitos y 33 personajes.
- Los números 220 y 245 se crean como placeholders para no perder 27 tenencias.
- Los estados legacy se mapean por `id_estado`: 2 → `owned`, 3 → `duplicated`.
- El encoding es mixto (UTF-8 dentro de columnas latin1); el ETL decodifica valor por valor.
- Las contraseñas se hashean con Argon2 y no se fuerza cambio.
- 421 tapas numeradas; 78 números sin tapa usan `sintapa.gif`.

```sh
uv sync --group etl
uv run python manage.py import_legacy --mysql-url "mysql://..." --dry-run
uv run python manage.py import_legacy --mysql-url "mysql://..." \
  --covers-source ../mislupin/app/tapas --commit
```

## Deploy en Dokploy

El compose de producción es [`compose.prod.yml`](compose.prod.yml). El runbook completo, con importación de la base, tapas, backups y troubleshooting, está en [`docs/deployment.md`](docs/deployment.md).

Los artefactos de importación se generan en `data/backups/` y no se versionan:

- `mislupins_legacy-data.dump`: datos de la app para restaurar después de migrar.
- `mislupins_legacy-full.dump`: backup completo de PostgreSQL.
- `covers.tar.gz`: las 421 tapas + `sintapa.gif`.

## Decisiones

Las principales están documentadas en [`docs/adr/`](docs/adr/):

- Django + HTMX + Alpine en lugar de un SPA.
- Usuario custom y aprobación manual.
- Faltantes derivados, no almacenados.
- Tapas como archivos estáticos.
- Django 6.1, la última versión estable.
- Passwords legacy hasheadas sin forzar cambio.
- Colecciones visibles para logueados y contacto por relay.
- Placeholders 220/245 y email nullable para cuentas legacy incompletas.

## Testing

```sh
make test
```

30 tests cubren health, home, catálogo, búsquedas HTMX, privacidad de colecciones, registro, login, encoding legacy, fallback de tapas, panel de detalle y el ciclo completo del toggle de colección.

## Licencia

GPLv3, igual que el proyecto original. Ver [`LICENSE`](LICENSE).
