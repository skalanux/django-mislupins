# Decisiones de arquitectura

## ADR-0001 · Django + HTMX + Alpine en lugar de un SPA

**Contexto:** el sitio original es un monolito PHP con formularios, grillas y búsquedas. Un SPA agrega una capa de API, estado cliente y build que no aporta valor a este dominio.

**Decisión:** server-rendered con Django y plantillas; HTMX para interacciones que necesitan el servidor; Alpine solo para estado efímero (menú móvil, dropdowns).

**Consecuencias:**

- Navegación y SEO simples.
- Menos JavaScript y menos estado duplicado.
- El backend sigue siendo la única fuente de verdad.
- Las respuestas HTMX son partials de Django reutilizables.

## ADR-0002 · Usuario custom y aprobación manual

**Contexto:** la comunidad es chica y el registro abierto invite a spam. El sitio original tenía usuarios creados a mano y contraseñas en texto plano.

**Decisión:** `accounts.Collector` desde el primer día, con email único, `is_active` como estado de aprobación y `must_change_password` para cuentas importadas.

**Consecuencias:**

- El admin aprueba con una acción masiva.
- El login rechaza usuarios inactivos por defecto.
- Las contraseñas se hashean con Argon2.
- Se puede agregar verificación de email sin migrar el modelo.

## ADR-0003 · Los faltantes se derivan

**Contexto:** el PHP completaba un array de 499 posiciones en cada lectura y guardaba solo los estados 2 y 3.

**Decisión:** guardar únicamente filas para números que el coleccionista tiene (`owned` o `duplicated`). Faltante = no hay fila.

**Consecuencias:**

- Menos datos y menos escrituras.
- Estadísticas simples con `COUNT`.
- El toggle puede crear, cambiar o borrar una fila.
- No se pueden representar “faltantes con detalle” sin una tabla aparte; si hace falta, se agrega una wishlist.

## ADR-0004 · Tapas como archivos estáticos

**Contexto:** hay 421 tapas GIF numeradas y un placeholder `sintapa.gif` que pesan ~60 MB.

**Decisión:** servirlas como archivos estáticos desde `static/covers/`, con `Issue.cover_filename` como nombre de archivo. No se suben por el admin en esta etapa.

**Consecuencias:**

- Simple y cacheable.
- El repositorio no incluye las 421 tapas; se copian en la migración.
- Si el volumen crece, se puede migrar a object storage sin cambiar el modelo.

## ADR-0005 · Django 6.1

**Contexto:** el proyecto arrancó con Django 5.2 LTS, pero se decidió usar la última versión estable.

**Decisión:** Django 6.1.x con Python 3.12 y PostgreSQL 17.

**Consecuencias:**

- Se usa `MAILERS` en lugar de los settings `EMAIL_*` deprecados.
- Compatibilidad con Python 3.12+.
- Actualizaciones más frecuentes que una LTS; conviene seguir las notas de cada release.
