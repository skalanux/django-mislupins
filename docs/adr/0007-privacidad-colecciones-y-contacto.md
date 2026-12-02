# Colecciones visibles para logueados y contacto por relay

El legacy exige login para ver otras colecciones, pero muestra el email de todos. `show_collection` existía en el modelo sin usarse.

Decidimos que las colecciones sean visibles solo para coleccionistas autenticados. Cada coleccionista puede ocultar la suya con `show_collection=False`; las colecciones ocultas no aparecen en coincidencias. El email nunca se muestra: el contacto se hace con un formulario que envía un email al destinatario, requiere login y tiene rate limit.

Esto elimina la exposición de direcciones del legacy y mantiene la barrera de login para ver colecciones ajenas. La mensajería interna queda fuera del MVP.
