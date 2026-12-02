# Django + HTMX + Alpine en lugar de un SPA

El sitio original es un monolito PHP con formularios, grillas y búsquedas. Un SPA agrega una capa de API, estado cliente y build que no aporta valor a este dominio.

Decidimos server-rendering con Django y plantillas; HTMX para interacciones que necesitan el servidor; Alpine solo para estado efímero (menú móvil, dropdowns). La navegación y el SEO quedan simples, hay menos JavaScript y el backend sigue siendo la única fuente de verdad. Las respuestas HTMX son partials de Django reutilizables.
