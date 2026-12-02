# Migración desde el PHP legacy

## Origen

- Proyecto PHP: `mislupin/` (PHP 7.4, MySQL 5.5, Docker).
- Base: `mislupin/db/mislupins/` con tablas MyISAM.
- Tapas: `mislupin/app/tapas/` (421 GIF numerados + `sintapa.gif`).
- No hay un dump SQL útil: `app/mislupins.sql` está vacío. Hay que levantar el datadir original.

## Datos reales

| Tabla legacy | Filas | Notas |
|---|---:|---|
| `coleccionistas` | 24 | 22 emails válidos, 1 vacío, 1 placeholder sin `@` |
| `coleccionista_ejemplares` | 5.609 | 21 coleccionistas con filas; estados 2 y 3 solamente |
| `ejemplares` | 497 | Faltan 220 y 245; `numero` viene con ceros (`001`..`499`) |
| `personajes` | 33 | `id=0` es Lúpin; 3 nombres truncados a 32 caracteres |
| `historietas` | 3.566 | 11 títulos vacíos; sin descripciones |
| `planitos` | 3.678 | 23 números sin planitos; descripciones no vacías |
| `estados` | 3 | Labels invertidos respecto al uso real |

No hay timestamps, foreign keys, vistas ni triggers. Todas las tablas son MyISAM y `latin1_swedish_ci`.

## Mapeo

| Legacy | Nuevo | Transformación |
|---|---|---|
| `coleccionistas` | `accounts.Collector` | `user_name` → `username`; `show_colec` → `show_collection`; password hasheada con Argon2 |
| `coleccionistas.email` | `Collector.email` | Se importa si es válido; vacío o inválido → `NULL` (ADR-0009) |
| `ejemplares` | `catalog.Issue` | `numero` → `number` entero; `220` y `245` se crean como placeholders (ADR-0008) |
| `ejemplares.tapa` | — | Columna vacía; el nombre de tapa se deriva de `static/covers/{number}.gif` |
| `estados` | — | No se importa; el estado real se decide por el `id_estado` de la tenencia |
| `coleccionista_ejemplares` | `collection.CollectionItem` | `2` → `owned`; `3` → `duplicated`; ausencia → faltante |
| `personajes` | `catalog.Character` | `nombre` → `name`; descripción y autor quedan vacíos; `id=0` se remapea a Lúpin |
| `historietas` | `catalog.Comic` | `id_ejemplar` → número; `id_personaje` → personaje; `titulo` → `title`; `position` conserva el orden |
| `planitos` | `catalog.Schematic` | `id_ejemplar` → número; `descripcion` → `description`; `position` conserva el orden |

### El trap de `estados`

Los labels de la tabla `estados` están invertidos respecto al uso real:

- `id_estado = 2` está etiquetado “Faltante”, pero el PHP lo usa como **existente**.
- `id_estado = 3` es **repetida**.
- `id_estado = 1` está etiquetado “Existente”, pero nunca se guarda: el faltante se deriva de la ausencia.

El ETL usa el `id_estado`, nunca el label. Un import que confíe en `estados.nombre` invierte todas las colecciones.

## Encoding

La base declara `latin1`, pero los bytes reales son mixtos:

- 2.092 valores son UTF-8 guardados dentro de columnas latin1.
- 1 valor es latin1 real (la descripción del estado 1).

Por eso el ETL lee con `charset="latin1"` y `use_unicode=False`, recibe bytes y decodifica valor por valor:

1. Intenta UTF-8.
2. Si falla, decodifica latin1.

No usar `mysqldump` con conversión automática de charset: corrompe los acentos. Valores de control: `Lúpin`, `Al Feñique`, `Cuestión de acentuación`.

## Comando ETL

```sh
uv sync --group etl

# Dry run: lee y valida, no escribe nada
uv run python manage.py import_legacy \
  --mysql-url "mysql://usuario:clave@127.0.0.1:3307/mislupins"

# Import real + copia de tapas
uv run python manage.py import_legacy \
  --mysql-url "mysql://usuario:clave@127.0.0.1:3307/mislupins" \
  --covers-source ../mislupin/app/tapas \
  --commit
```

- `--mysql-url` también se puede pasar por `LEGACY_DATABASE_URL`.
- Sin `--commit` es dry-run.
- El comando es idempotente: se puede correr dos veces sin duplicar filas.
- `--covers-source` copia los GIF a `static/covers/`; si se omite, usa las tapas que ya estén ahí.
- Las tapas quedan fuera de Git (`static/covers/*.gif`), salvo `205.gif` y `sintapa.gif`.

## Reglas de importación

- **Números 220 y 245**: se crean como `Issue` placeholders con su tapa; sus 27 tenencias se importan.
- **Tapas**: 421 numeradas; 419 coinciden con el catálogo, 220 y 245 también. Los 78 números sin tapa (100, 136, 150 y 425–499) usan `sintapa.gif`.
- **Estados**: `2` → `owned`, `3` → `duplicated`; `1` no se importa.
- **Emails**: válidos se importan; vacío o inválido queda `NULL`.
- **Passwords**: se hashea la contraseña original con Argon2; no se fuerza cambio (ADR-0006).
- **Contenido**: `Comic.title` admite blank y la UI muestra “(sin título)”; `position` preserva el orden legacy.
- **Fechas**: `publication_date` queda `NULL`; el legacy no tiene fechas confiables.
- **Timestamps**: `created_at`/`updated_at` reciben la fecha de la migración; no son históricos.

## Validación de la importación

El ETL se probó contra una copia real del datadir en una base Postgres temporal. Resultado:

| Métrica | Resultado |
|---|---:|
| Números | 499 |
| Coleccionistas | 24 |
| Personajes | 33 |
| Historietas | 3.566 |
| Planitos | 3.678 |
| Tenencias | 5.609 |
| `owned` | 5.243 |
| `duplicated` | 366 |
| Tenencias de 220/245 | 27 |
| Emails nulos | 2 |
| Títulos vacíos | 11 |
| Números con tapa | 421 |
| Números con `sintapa.gif` | 78 |

La segunda ejecución mantuvo exactamente los mismos conteos.

## Levantar el MySQL legacy

```sh
cp -a mislupin/db /tmp/opencode/mislupins-legacy-db
chmod -R a+rwX /tmp/opencode/mislupins-legacy-db

docker run --rm --name mislupins-legacy \
  -p 3307:3306 \
  -v /tmp/opencode/mislupins-legacy-db:/var/lib/mysql \
  mysql:5.5
```

Usar una copia, nunca el datadir original. En ARM, agregar `--platform linux/amd64`; solo se usa para exportar, nunca en producción.

## Riesgos y notas

- **Passwords débiles**: las 24 son plaintext de 4–15 caracteres. La decisión de hashearlas sin reset está en ADR-0006; queda registrado el riesgo.
- **`ejemplares` sin PK ni índices**: la integridad es accidental; el ETL valida referencias.
- **27 tenencias huérfanas**: se resuelven con los placeholders 220/245.
- **3 coleccionistas sin tenencias** y **el número 3 sin dueños**: se importan/omiten tal cual; verificar si es un dato real.
- **Nombres de personajes truncados**: 3 nombres llegan al límite de 32 caracteres; no hay otra fuente en el legacy.
- **Títulos/planitos duplicados**: son normales entre números distintos; no agregar constraints únicos por título o descripción.
- **Sin timestamps**: no mostrar las fechas de migración como históricas.

## Cuentas demo

`seed_demo` crea `colec1`/`test` y `colec2`/`test2` solo para desarrollo. No se importan desde el legacy.
