# Roadmap

## Fase 0 · Base

- [x] Proyecto Django 6.1 con `uv`.
- [x] Settings separados base/dev/prod.
- [x] PostgreSQL en Compose.
- [x] Tailwind, HTMX y Alpine self-hosted.
- [x] Usuario custom `Collector`.
- [x] Login, logout, registro con aprobación y reset de contraseña.
- [x] Admin con acción de aprobación.
- [x] Catálogo, búsquedas y detalle de número.
- [x] Colección con grilla histórica, toggle HTMX y estadísticas.
- [x] Tests iniciales y CI.

## Fase 1 · Datos reales

- [x] Comando `import_legacy` idempotente, con dry-run y `--commit`.
- [x] Levantar MySQL 5.5 sobre una copia del datadir y validar conteos.
- [x] Decodificación valor por valor (UTF-8 dentro de columnas latin1).
- [x] Importar 499 números, 33 personajes, 3.566 historietas y 3.678 planitos.
- [x] Importar 24 coleccionistas y 5.609 tenencias.
- [x] Hashear contraseñas legacy sin forzar cambio.
- [x] Crear placeholders 220/245 y preservar sus 27 tenencias.
- [x] Copiar 421 tapas y usar `sintapa.gif` en las 78 faltantes.
- [x] Reporte de validación y prueba de idempotencia contra una base temporal.
- [ ] Ejecutar la importación real sobre la base de producción.
- [ ] Revisar manualmente los 2 emails inválidos, los 3 personajes truncados y el número 3 sin dueños.

## Fase 2 · Catálogo completo

- [ ] Fechas de publicación reales.
- [ ] Búsqueda con `pg_trgm` + `unaccent`.
- [ ] Índices GIN y pruebas de `EXPLAIN`.
- [ ] Contenido completo de cada número.
- [ ] Metadatos SEO, sitemap y redirects desde las URLs PHP.

## Fase 3 · Cuentas

- [ ] Verificación de email al registrarse.
- [ ] `django-axes` para rate limit de login.
- [ ] Cambio de contraseña y de email.
- [ ] Perfil público del coleccionista.
- [ ] Visibilidad de la colección (`show_collection`).
- [ ] 2FA opcional (TOTP).

## Fase 4 · Comunidad y canjes

- [ ] Directorio de lupinautas.
- [ ] Vista de canjes: repetidas de uno que le faltan al otro.
- [ ] Contacto sin exponer emails (formulario o relay).
- [ ] Exportar e imprimir colección.
- [ ] Notificaciones por email.

## Fase 5 · Producción

- [x] Imagen Docker de producción.
- [x] Healthcheck de la aplicación.
- [x] `manage.py check --deploy` limpio.
- [ ] Caddy/Nginx con TLS y estáticos.
- [ ] Backups de PostgreSQL y tapas.
- [ ] Monitoreo y alertas.
- [ ] Restauración de backup probada.

## Fase 6 · Calidad

- [ ] Playwright para login, búsqueda y toggle.
- [ ] Accesibilidad: foco, teclado, contraste y estados no solo por color.
- [ ] Responsive de la grilla en pantallas chicas.
- [ ] Cobertura mínima de servicios y ETL.
- [ ] Documentación de operación.
