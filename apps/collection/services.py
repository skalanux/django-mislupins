from dataclasses import dataclass

from django.db.models import Count

from .models import CollectionItem

FIRST_YEAR = 1966
TOTAL_ISSUES = 499


@dataclass(frozen=True)
class CollectionStats:
    total: int
    in_possession: int
    missing: int
    duplicated: int
    percent: float


def issue_year(number: int) -> int:
    """Año de publicación según la grilla histórica de Mis Lupins.

    Los números 1 a 15 corresponden a 1966; a partir del 16 se agrupan de a 12.
    """
    if number <= 15:
        return FIRST_YEAR
    return 1967 + (number - 16) // 12


def build_collection_years(issues, items_by_issue):
    """Arma las filas de la grilla por año, con 12 columnas desde 1967."""
    by_year: dict[int, list] = {}
    for issue in issues:
        by_year.setdefault(issue_year(issue.number), []).append(issue)

    years = []
    for year in sorted(by_year):
        year_issues = by_year[year]
        if year == FIRST_YEAR:
            cells = [
                {"issue": issue, "item": items_by_issue.get(issue.number)}
                for issue in year_issues
            ]
            columns = len(cells)
        else:
            cells = [None] * 12
            for issue in year_issues:
                month = (issue.number - 16) % 12
                cells[month] = {
                    "issue": issue,
                    "item": items_by_issue.get(issue.number),
                }
            columns = 12
        years.append({"year": year, "cells": cells, "columns": columns})
    return years


def collection_stats(collector) -> CollectionStats:
    counts = (
        CollectionItem.objects.filter(collector=collector)
        .values("state")
        .annotate(total=Count("id"))
    )
    by_state = {row["state"]: row["total"] for row in counts}
    owned = by_state.get(CollectionItem.State.OWNED, 0)
    duplicated = by_state.get(CollectionItem.State.DUPLICATED, 0)
    in_possession = owned + duplicated
    missing = max(TOTAL_ISSUES - in_possession, 0)
    percent = round(in_possession * 100 / TOTAL_ISSUES, 1)
    return CollectionStats(
        total=TOTAL_ISSUES,
        in_possession=in_possession,
        missing=missing,
        duplicated=duplicated,
        percent=percent,
    )
