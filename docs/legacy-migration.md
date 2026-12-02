# Migración desde el PHP legacy

## Origen

- Proyecto PHP: `mislupin/` (PHP 7.4, MySQL 5.5, Docker).
- Base: `mislupin/db/mislupins/` con tablas MyISAM.
- Tapas: `mislupin/app/tapas/` (421 GIF numerados + `sintapa.gif`).
- No hay un dump SQL útil: `app/mislupins.sql` está vacío. Hay que levantar el datadir original.

## Tablas

| Legacy | Nueva | Notas |
|---|---|---|
| `coleccionistas` | `accounts_collector` | `user_name` → `username`, `password` → hash Argon2 |
| `coleccionista_ejemplares` | `collection_collectionitem` | estados 2/3 → `owned`/`duplicated`; estado 1 no se guarda |
| `ejemplares` | `catalog_issue` | `id`/`numero` → `number`; faltan fechas reales |
| `personajes` | `catalog_character` | nombre, descripción, autor |
| `historietas` | `catalog_comic` | join por `id_ejemplar` |
| `planitos` | `catalog_schematic` | descripción y número |
| `estados` | — | reemplazada por el enum `owned`/`duplicated` |

## Pasos

1. Levantar el MySQL original:

   ```sh
   docker run --rm --platform linux/amd64 \
     -v "$PWD/mislupin/db:/var/lib/mysql" \
     -e MYSQL_ROOT_PASSWORD=root \
     -p 3307:3306 mysql:5.5
   ```

   En ARM, `--platform linux/amd64` usa emulación. Solo se usa para exportar, nunca en producción.

2. Conectarse y revisar conteos:

   ```sql
   SELECT COUNT(*) FROM ejemplares;
   SELECT COUNT(*) FROM coleccionistas;
   SELECT COUNT(*) FROM coleccionista_ejemplares;
   SELECT COUNT(*) FROM historietas;
   SELECT COUNT(*) FROM planitos;
   ```

3. Exportar con un ETL en Python (`pymysql` + `psycopg`). No usar conversores automáticos de dump: hay que transformar estados, normalizar fechas y manejar charset.

4. Charset: el sitio declara ISO-8859-1. Leer con `charset='latin1'` y escribir UTF-8 en PostgreSQL. Validar acentos en personajes y planitos.

5. Usuarios:

   - Hashear la contraseña original con `make_password` en la importación.
   - Marcar `must_change_password=True` y forzar el cambio en el primer login.
   - No conservar el dump con contraseñas en texto plano; `data/legacy/` está en `.gitignore`.

6. Estados:

   - `id_estado = 2` → `owned`.
   - `id_estado = 3` → `duplicated`.
   - `id_estado = 1` no se inserta; se deriva como faltante.

7. Tapas:

   - Copiar `app/tapas/*.gif` a `static/covers/`.
   - `Issue.cover_filename` guarda solo el nombre del archivo.
   - Faltan las tapas 100, 136 y 150; usar `sintapa.gif` como fallback.

8. Validación posterior:

   - 499 números.
   - 421 tapas + `sintapa.gif`.
   - Suma de colecciones por usuario.
   - Emails y usernames únicos.
   - Planitos/historietas huérfanos = 0.
   - Revisar fechas nulas o inválidas.

## Cuentas demo

`seed_demo` crea `colec1`/`test` y `colec2`/`test2` solo para desarrollo. No se importan desde el legacy.
