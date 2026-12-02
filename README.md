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
- Colección con grilla histórica 1966–2007, estados y estadísticas.
- Catálogo de 499 números con tapas, planitos e historietas (datos demo).
- Admin de Django para aprobar usuarios y editar el catálogo.

Todavía falta la migración real de los datos legacy y el módulo de canjes.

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

El plan está en [`docs/legacy-migration.md`](docs/legacy-migration.md). Resumen:

- Levantar el MySQL 5.5 original con el datadir existente.
- Exportar con un ETL en Python, no con conversores automáticos.
- Convertir latin1 → UTF-8.
- Mapear estados 1/2/3 a faltante/`owned`/`duplicated`.
- Hashear las contraseñas en la importación y marcar `must_change_password`.
- Copiar las 421 tapas numeradas y `sintapa.gif`.

## Decisiones

Las principales están documentadas en [`docs/decisions.md`](docs/decisions.md):

- Django + HTMX + Alpine en lugar de un SPA.
- Usuario custom y aprobación manual.
- Faltantes derivados, no almacenados.
- Tapas como archivos estáticos.
- Django 6.1, la última versión estable.

## Testing

```sh
make test
```

17 tests cubren health, home, catálogo, búsquedas HTMX, registro, login y el ciclo completo del toggle de colección.

## Licencia

GPLv3, igual que el proyecto original. Ver [`LICENSE`](LICENSE).
