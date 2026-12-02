# Email nullable en cuentas legacy

`Collector.email` es único y lo usamos para reset de contraseña y contacto. La base legacy tiene 24 cuentas: 22 emails válidos, 1 vacío y 1 placeholder sin `@`.

Decidimos permitir `email = NULL` y no inventar direcciones. Esas dos cuentas se importan sin email; pueden seguir ingresando con su contraseña histórica, pero el reset y el contacto quedan disponibles recién cuando un administrador cargue una dirección válida.
