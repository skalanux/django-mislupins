from django.contrib.auth.models import AbstractUser
from django.db import models


class Collector(AbstractUser):
    """Usuario de la comunidad. Se llama Collector para no chocar con User."""

    email = models.EmailField("email", unique=True)
    must_change_password = models.BooleanField(
        "debe cambiar la contraseña",
        default=False,
        help_text="Se marca al importar cuentas antiguas o al resetear una clave.",
    )
    show_collection = models.BooleanField(
        "mostrar la colección",
        default=True,
        help_text="Permite que otros coleccionistas vean qué números tenés.",
    )
    created_at = models.DateTimeField("creado", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        verbose_name = "coleccionista"
        verbose_name_plural = "coleccionistas"

    def __str__(self):
        return self.username
