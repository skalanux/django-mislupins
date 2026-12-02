import os
import shutil
from pathlib import Path
from urllib.parse import unquote, urlparse

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import transaction

from apps.accounts.models import Collector
from apps.catalog.models import Character, Comic, Issue, Schematic
from apps.collection.models import CollectionItem

LEGACY_STATE_MAP = {
    2: CollectionItem.State.OWNED,
    3: CollectionItem.State.DUPLICATED,
}

LEGACY_TABLES = (
    "coleccionistas",
    "coleccionista_ejemplares",
    "ejemplares",
    "historietas",
    "personajes",
    "planitos",
)


def decode_legacy_text(value) -> str:
    """Decodifica texto de la base legacy, que mezcla UTF-8 y latin1.

    Los bytes se guardaron como UTF-8 en columnas latin1, salvo un valor
    aislado que sí es latin1. Intentamos UTF-8 primero y caemos a latin1.
    """
    if value is None:
        return ""
    if isinstance(value, bytes):
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError:
            return value.decode("latin1")
    return str(value)


class Command(BaseCommand):
    help = (
        "Importa la base MySQL legacy de Mis Lupins a PostgreSQL. "
        "Sin --commit hace un dry-run y no escribe nada."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--mysql-url",
            default=os.environ.get("LEGACY_DATABASE_URL"),
            help="URL mysql://usuario:clave@host:puerto/base. También LEGACY_DATABASE_URL.",
        )
        parser.add_argument(
            "--covers-source",
            type=Path,
            default=None,
            help="Directorio con las tapas legacy (app/tapas). Si se omite, usa static/covers.",
        )
        parser.add_argument(
            "--commit",
            action="store_true",
            help="Escribe en PostgreSQL. Sin esta bandera solo valida y reporta.",
        )

    def handle(self, *args, **options):
        mysql_url = options["mysql_url"]
        if not mysql_url:
            raise CommandError(
                "Falta --mysql-url o la variable LEGACY_DATABASE_URL. "
                "Ejemplo: mysql://mislupins:clave@127.0.0.1:3307/mislupins"
            )

        try:
            import pymysql
        except ImportError as exc:
            raise CommandError(
                "Falta pymysql. Instalalo con: uv sync --group etl"
            ) from exc

        params = self._parse_mysql_url(mysql_url)
        try:
            connection = pymysql.connect(
                charset="latin1",
                use_unicode=False,
                cursorclass=pymysql.cursors.DictCursor,
                **params,
            )
        except pymysql.MySQLError as exc:
            raise CommandError(f"No se pudo conectar a MySQL: {exc}") from exc

        try:
            with connection.cursor() as cursor:
                tables = {
                    table: self._read_table(cursor, table)
                    for table in LEGACY_TABLES
                }
        finally:
            connection.close()

        self._report_source(tables)
        self._validate(tables)

        covers_source = options["covers_source"]
        if covers_source is not None:
            covers_source = covers_source.expanduser().resolve()
            if not covers_source.exists():
                raise CommandError(f"No existe el directorio de tapas: {covers_source}")

        if not options["commit"]:
            self.stdout.write(
                self.style.WARNING(
                    "Dry run: no se escribió nada. Usá --commit para importar."
                )
            )
            return

        with transaction.atomic():
            self._import(tables, covers_source)

        self.stdout.write(self.style.SUCCESS("Importación legacy terminada."))

    def _parse_mysql_url(self, url: str) -> dict:
        parsed = urlparse(url)
        if parsed.scheme not in {"mysql", "mariadb"}:
            raise CommandError("La URL legacy debe empezar con mysql:// o mariadb://.")
        database = parsed.path.lstrip("/")
        if not parsed.hostname or not database:
            raise CommandError("La URL legacy debe incluir host y nombre de base.")
        return {
            "host": parsed.hostname,
            "port": parsed.port or 3306,
            "user": unquote(parsed.username or ""),
            "password": unquote(parsed.password or ""),
            "database": database,
        }

    def _read_table(self, cursor, table: str) -> list[dict]:
        order = ""
        if table in {"historietas", "planitos"}:
            order = " ORDER BY id_ejemplar, id"
        elif table == "coleccionista_ejemplares":
            order = " ORDER BY id_coleccionista, id_ejemplar"
        cursor.execute(f"SELECT * FROM `{table}`{order}")
        return list(cursor.fetchall())

    def _report_source(self, tables: dict[str, list[dict]]) -> None:
        counts = ", ".join(f"{table}={len(rows)}" for table, rows in tables.items())
        self.stdout.write(f"Legacy: {counts}")

        issue_ids = {int(row["id"]) for row in tables["ejemplares"]}
        missing_issues = sorted(set(range(1, 500)) - issue_ids)
        if missing_issues:
            self.stdout.write(
                self.style.WARNING(
                    "Números ausentes en ejemplares: "
                    + ", ".join(str(number) for number in missing_issues)
                )
            )

        orphan_items = [
            row
            for row in tables["coleccionista_ejemplares"]
            if int(row["id_ejemplar"]) not in range(1, 500)
        ]
        if orphan_items:
            self.stdout.write(
                self.style.WARNING(
                    f"Tenencias con número fuera de 1..499: {len(orphan_items)}"
                )
            )

        invalid_emails = 0
        empty_emails = 0
        for row in tables["coleccionistas"]:
            email = decode_legacy_text(row["email"]).strip()
            if not email:
                empty_emails += 1
                continue
            try:
                validate_email(email)
            except ValidationError:
                invalid_emails += 1
        if empty_emails or invalid_emails:
            self.stdout.write(
                self.style.WARNING(
                    f"Emails legacy inválidos: {invalid_emails}; vacíos: {empty_emails}"
                )
            )

        empty_titles = sum(
            1
            for row in tables["historietas"]
            if not decode_legacy_text(row["titulo"]).strip()
        )
        if empty_titles:
            self.stdout.write(
                self.style.WARNING(f"Historietas con título vacío: {empty_titles}")
            )

        state_counts: dict[int, int] = {}
        for row in tables["coleccionista_ejemplares"]:
            state = int(row["id_estado"])
            state_counts[state] = state_counts.get(state, 0) + 1
        self.stdout.write(
            "Estados legacy: "
            + ", ".join(f"{state}={count}" for state, count in sorted(state_counts.items()))
        )

    def _validate(self, tables: dict[str, list[dict]]) -> None:
        issue_ids = {int(row["id"]) for row in tables["ejemplares"]}
        character_ids = {int(row["id"]) for row in tables["personajes"]}
        # Los números 220 y 245 no están en ejemplares pero se crean como placeholders.
        valid_issues = set(range(1, 500))

        comic_orphans = [
            row
            for row in tables["historietas"]
            if int(row["id_ejemplar"]) not in valid_issues
            or int(row["id_personaje"]) not in character_ids
        ]
        planito_orphans = [
            row
            for row in tables["planitos"]
            if int(row["id_ejemplar"]) not in valid_issues
        ]
        if comic_orphans:
            self.stdout.write(
                self.style.WARNING(f"Historietas huérfanas: {len(comic_orphans)}")
            )
        if planito_orphans:
            self.stdout.write(
                self.style.WARNING(f"Planitos huérfanos: {len(planito_orphans)}")
            )

        invalid_states = {
            int(row["id_estado"])
            for row in tables["coleccionista_ejemplares"]
            if int(row["id_estado"]) not in LEGACY_STATE_MAP
        }
        if invalid_states:
            self.stdout.write(
                self.style.WARNING(
                    "Estados legacy desconocidos: "
                    + ", ".join(str(state) for state in sorted(invalid_states))
                )
            )

        # Solo se informa: el catálogo legacy tiene 497 filas y se completan 220/245.
        self.stdout.write(
            f"Catálogo legacy: {len(issue_ids)} filas; se crearán 499 números."
        )

    def _import(self, tables: dict[str, list[dict]], covers_source: Path | None) -> None:
        covers_dir = Path(settings.BASE_DIR) / "static" / "covers"
        covers_dir.mkdir(parents=True, exist_ok=True)

        if covers_source is not None:
            copied = 0
            for source in sorted(covers_source.glob("*.gif")):
                shutil.copy2(source, covers_dir / source.name)
                copied += 1
            self.stdout.write(f"Tapas copiadas: {copied}")

        cover_numbers = {
            int(path.stem)
            for path in covers_dir.glob("*.gif")
            if path.stem.isdigit()
        }

        issues: dict[int, Issue] = {}
        for number in range(1, 500):
            cover_filename = f"{number}.gif" if number in cover_numbers else "sintapa.gif"
            issue, _ = Issue.objects.update_or_create(
                number=number,
                defaults={"cover_filename": cover_filename},
            )
            issues[number] = issue

        characters: dict[int, Character] = {}
        for row in tables["personajes"]:
            name = decode_legacy_text(row["nombre"]).strip()
            if not name:
                continue
            character, _ = Character.objects.update_or_create(
                name=name,
                defaults={"description": "", "author": ""},
            )
            characters[int(row["id"])] = character

        collectors: dict[int, Collector] = {}
        invalid_email_count = 0
        for row in tables["coleccionistas"]:
            username = decode_legacy_text(row["user_name"]).strip()
            if not username:
                continue
            email = decode_legacy_text(row["email"]).strip().lower() or None
            if email:
                try:
                    validate_email(email)
                except ValidationError:
                    email = None
                    invalid_email_count += 1
            if email and (
                Collector.objects.filter(email__iexact=email)
                .exclude(username=username)
                .exists()
            ):
                email = None
                invalid_email_count += 1

            password = decode_legacy_text(row["password"])
            show_collection = bool(row["show_colec"])
            collector, created = Collector.objects.get_or_create(
                username=username,
                defaults={
                    "email": email,
                    "show_collection": show_collection,
                    "is_active": True,
                    "password": make_password(password),
                },
            )
            if not created:
                collector.email = email
                collector.show_collection = show_collection
                collector.save(update_fields=["email", "show_collection"])
            collectors[int(row["id"])] = collector

        comics = 0
        comic_positions: dict[int, int] = {}
        for row in tables["historietas"]:
            issue_number = int(row["id_ejemplar"])
            issue = issues.get(issue_number)
            character = characters.get(int(row["id_personaje"]))
            if issue is None or character is None:
                continue
            position = comic_positions.get(issue_number, 0) + 1
            comic_positions[issue_number] = position
            Comic.objects.update_or_create(
                issue=issue,
                character=character,
                title=decode_legacy_text(row["titulo"]),
                defaults={"position": position, "description": ""},
            )
            comics += 1

        planitos = 0
        planito_positions: dict[int, int] = {}
        for row in tables["planitos"]:
            issue = issues.get(int(row["id_ejemplar"]))
            description = decode_legacy_text(row["descripcion"]).strip()
            if issue is None or not description:
                continue
            position = planito_positions.get(issue.number, 0) + 1
            planito_positions[issue.number] = position
            Schematic.objects.update_or_create(
                issue=issue,
                description=description,
                defaults={"position": position},
            )
            planitos += 1

        items = []
        skipped_items = 0
        for row in tables["coleccionista_ejemplares"]:
            state = LEGACY_STATE_MAP.get(int(row["id_estado"]))
            collector = collectors.get(int(row["id_coleccionista"]))
            issue = issues.get(int(row["id_ejemplar"]))
            if state is None or collector is None or issue is None:
                skipped_items += 1
                continue
            items.append(
                CollectionItem(
                    collector=collector,
                    issue=issue,
                    state=state,
                    detail=decode_legacy_text(row["detalle"]),
                )
            )

        CollectionItem.objects.bulk_create(
            items,
            batch_size=1000,
            update_conflicts=True,
            unique_fields=["collector", "issue"],
            update_fields=["state", "detail"],
        )

        self.stdout.write(
            "Importado: "
            f"{len(issues)} números, "
            f"{len(characters)} personajes, "
            f"{len(collectors)} coleccionistas, "
            f"{comics} historietas, "
            f"{planitos} planitos, "
            f"{len(items)} tenencias."
        )
        if skipped_items:
            self.stdout.write(
                self.style.WARNING(f"Tenencias omitidas: {skipped_items}")
            )
        if invalid_email_count:
            self.stdout.write(
                self.style.WARNING(
                    f"Cuentas sin email válido: {invalid_email_count}"
                )
            )
