from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Issue(models.Model):
    """Un número de la revista Lúpin (1 a 499)."""

    number = models.PositiveSmallIntegerField(
        "número",
        unique=True,
        validators=[MinValueValidator(1), MaxValueValidator(499)],
    )
    publication_date = models.DateField("fecha de publicación", null=True, blank=True)
    cover_filename = models.CharField(
        "archivo de tapa",
        max_length=120,
        blank=True,
        default="sintapa.gif",
        help_text="Nombre del archivo dentro de static/covers/.",
    )
    created_at = models.DateTimeField("creado", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        ordering = ["number"]
        verbose_name = "número"
        verbose_name_plural = "números"

    def __str__(self):
        return f"Número {self.number}"

    @property
    def cover_static(self):
        return f"covers/{self.cover_filename or 'sintapa.gif'}"


class Character(models.Model):
    """Personaje de historieta (Lúpin, Resorte, etc.)."""

    name = models.CharField("nombre", max_length=120, unique=True)
    description = models.TextField("descripción", blank=True)
    author = models.CharField("autor", max_length=120, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "personaje"
        verbose_name_plural = "personajes"

    def __str__(self):
        return self.name


class Comic(models.Model):
    """Una historieta publicada en un número."""

    issue = models.ForeignKey(
        Issue,
        on_delete=models.CASCADE,
        related_name="comics",
        verbose_name="número",
    )
    character = models.ForeignKey(
        Character,
        on_delete=models.PROTECT,
        related_name="comics",
        verbose_name="personaje",
    )
    title = models.CharField("título", max_length=200, blank=True)
    description = models.TextField("descripción", blank=True)
    position = models.PositiveSmallIntegerField(
        "posición",
        null=True,
        blank=True,
        help_text="Orden de publicación dentro del número, preservado del legacy.",
    )

    class Meta:
        ordering = ["issue__number", "position", "title"]
        verbose_name = "historieta"
        verbose_name_plural = "historietas"
        indexes = [
            models.Index(fields=["title"]),
        ]

    def __str__(self):
        return f"{self.character}: {self.title} (#{self.issue.number})"


class Schematic(models.Model):
    """Un planito o nota publicada en un número."""

    issue = models.ForeignKey(
        Issue,
        on_delete=models.CASCADE,
        related_name="schematics",
        verbose_name="número",
    )
    description = models.CharField("descripción", max_length=250)
    position = models.PositiveSmallIntegerField(
        "posición",
        null=True,
        blank=True,
        help_text="Orden de publicación dentro del número, preservado del legacy.",
    )

    class Meta:
        ordering = ["issue__number", "position", "description"]
        verbose_name = "planito"
        verbose_name_plural = "planitos"
        indexes = [
            models.Index(fields=["description"]),
        ]

    def __str__(self):
        return f"{self.description} (#{self.issue.number})"
