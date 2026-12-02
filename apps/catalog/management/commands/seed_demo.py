from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Character, Comic, Issue, Schematic
from apps.collection.models import CollectionItem

Collector = get_user_model()


CHARACTERS = [
    ("Lúpin", "El aviador de las historietas de Lúpin."),
    ("Resorte", "El compañero mecánico de Lúpin."),
    ("Hercu Sansonacho", "El fortachón de la revista."),
    ("Bicho y Gordi", "Dos amigos inseparables."),
    ("Al Feñique", "El personaje flaquito."),
    ("Mosca Kid", "El western de la revista."),
]

PLANITOS = [
    "pelota de trapo",
    "muñeca",
    "mosquitero",
    "radio",
    "luces audiorítmicas",
    "calentador solar",
    "pulqui",
    "radio FM",
    "vúmetro",
    "pucará UA-180",
]

COMICS = [
    ("Lúpin", "El globo aerostático"),
    ("Resorte", "La máquina del tiempo"),
    ("Hercu Sansonacho", "Fuerza sobrehumana"),
    ("Bicho y Gordi", "Una aventura de pesca"),
    ("Al Feñique", "El invento del siglo"),
    ("Mosca Kid", "El duelo del desierto"),
]


class Command(BaseCommand):
    help = "Crea datos de demostración: 499 números, contenido y usuarios de prueba."

    @transaction.atomic
    def handle(self, *args, **options):
        self._seed_issues()
        characters = self._seed_characters()
        self._seed_content(characters)
        self._seed_collectors()
        self.stdout.write(
            self.style.SUCCESS(
                "Demo lista: "
                f"{Issue.objects.count()} números, "
                f"{Character.objects.count()} personajes, "
                f"{Collector.objects.count()} coleccionistas."
            )
        )

    def _seed_issues(self):
        existing = set(Issue.objects.values_list("number", flat=True))
        new_issues = [
            Issue(
                number=number,
                cover_filename="205.gif" if number == 205 else "sintapa.gif",
            )
            for number in range(1, 500)
            if number not in existing
        ]
        Issue.objects.bulk_create(new_issues, batch_size=500)
        self.stdout.write(f"Números nuevos: {len(new_issues)}")

    def _seed_characters(self):
        characters = {}
        for name, description in CHARACTERS:
            character, _ = Character.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )
            characters[name] = character
        return characters

    def _seed_content(self, characters):
        issues = {issue.number: issue for issue in Issue.objects.all()}
        for index in range(1, 25):
            issue = issues.get(index)
            if issue is None:
                continue

            character_name, title = COMICS[(index - 1) % len(COMICS)]
            Comic.objects.get_or_create(
                issue=issue,
                character=characters[character_name],
                title=title,
            )
            Schematic.objects.get_or_create(
                issue=issue,
                description=PLANITOS[(index - 1) % len(PLANITOS)],
            )
            Schematic.objects.get_or_create(
                issue=issue,
                description=PLANITOS[index % len(PLANITOS)],
            )

    def _seed_collectors(self):
        issues = list(Issue.objects.order_by("number"))

        self._upsert_collector(
            username="colec1",
            email="colec1@example.com",
            password="test",
            is_staff=True,
            is_superuser=True,
        )
        self._upsert_collector(
            username="colec2",
            email="colec2@example.com",
            password="test2",
            is_staff=False,
            is_superuser=False,
        )

        colec1 = Collector.objects.get(username="colec1")
        colec2 = Collector.objects.get(username="colec2")

        for issue in issues:
            if issue.number % 9 == 0:
                state = CollectionItem.State.DUPLICATED
            elif issue.number % 3 == 0:
                state = CollectionItem.State.OWNED
            else:
                continue
            CollectionItem.objects.update_or_create(
                collector=colec1,
                issue=issue,
                defaults={"state": state},
            )

        for issue in issues:
            if issue.number % 11 == 0:
                state = CollectionItem.State.DUPLICATED
            elif issue.number % 5 == 0:
                state = CollectionItem.State.OWNED
            else:
                continue
            CollectionItem.objects.update_or_create(
                collector=colec2,
                issue=issue,
                defaults={"state": state},
            )

    def _upsert_collector(
        self, username, email, password, is_staff=False, is_superuser=False
    ):
        collector, created = Collector.objects.get_or_create(
            username=username,
            defaults={"email": email},
        )
        collector.email = email
        collector.is_active = True
        collector.is_staff = is_staff
        collector.is_superuser = is_superuser
        collector.set_password(password)
        collector.save()
        if created:
            self.stdout.write(f"Coleccionista creado: {username}")
        else:
            self.stdout.write(f"Coleccionista actualizado: {username}")
