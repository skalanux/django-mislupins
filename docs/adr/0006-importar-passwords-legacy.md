# Importar contraseñas legacy hasheadas sin forzar cambio

La base PHP guarda las contraseñas en texto plano. Decidimos importar todas las cuentas legacy y hashear la contraseña original con Argon2 durante la migración, para que los usuarios históricos puedan seguir ingresando con la misma contraseña. No se marca `must_change_password` ni se fuerza un reset.

Las contraseñas legacy pueden ser débiles o estar comprometidas; el hash no mejora su entropía. Si más adelante se quiere forzar un cambio, se puede hacer con una campaña o un flag nuevo. Las cuentas sin email válido quedan para reset asistido por un administrador. El dump con texto plano no se conserva en el repositorio.
