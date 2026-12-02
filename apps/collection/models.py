from django.conf import settings
from django.db import models


class CollectionItem(models.Model):
    """Tenencia de un número por parte de un coleccionista.

    Los números faltantes no se guardan: se derivan de la ausencia de fila.
    """

    class State(models.TextChoices):
        OWNED = "owned", "Existente"
        DUPLICATED = "duplicated", "Repetida"

    collector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="collection_items",
        verbose_name="coleccionista",
    )
    issue = models.ForeignKey(
        "catalog.Issue",
        on_delete=models.CASCADE,
        related_name="collection_items",
        verbose_name="número",
    )
    state = models.CharField("estado", max_length=12, choices=State.choices)
    detail = models.CharField("detalle", max_length=200, blank=True)
    created_at = models.DateTimeField("creado", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        ordering = ["issue__number"]
        verbose_name = "número en colección"
        verbose_name_plural = "números en colección"
        constraints = [
            models.UniqueConstraint(
                fields=["collector", "issue"],
                name="unique_collection_item_per_collector",
            )
        ]
        indexes = [
            models.Index(fields=["issue", "state"]),
        ]

    def __str__(self):
        return f"{self.collector} · {self.issue} · {self.get_state_display()}"
