# Usuario custom y aprobación manual

La comunidad es chica y el registro abierto invita al spam. El sitio original tenía usuarios creados a mano y contraseñas en texto plano.

Decidimos usar `accounts.Collector` desde el primer día, con email único e `is_active` como estado de aprobación. Las cuentas legacy se importan con su contraseña original hasheada, sin forzar cambio (ver `docs/adr/0006-importar-passwords-legacy.md`).

El admin aprueba con una acción masiva, el login rechaza usuarios inactivos por defecto y las contraseñas se hashean con Argon2. Se puede agregar verificación de email sin migrar el modelo.
