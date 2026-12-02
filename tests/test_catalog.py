import pytest
from django.urls import reverse

from apps.catalog.models import Character, Comic, Issue, Schematic


@pytest.fixture
def catalog(db):
    issue = Issue.objects.create(number=1)
    character = Character.objects.create(name="Lúpin")
    Comic.objects.create(issue=issue, character=character, title="El globo")
    Schematic.objects.create(issue=issue, description="radio a galena")
    return issue


def test_issue_detail(client, catalog):
    response = client.get(reverse("catalog:issue_detail", args=[catalog.number]))
    content = response.content.decode()
    assert response.status_code == 200
    assert "Número 1" in content
    assert "radio a galena" in content
    assert "El globo" in content


def test_planitos_search_returns_partial_for_htmx(client, catalog):
    response = client.get(
        reverse("catalog:planitos"),
        {"q": "radio"},
        HTTP_HX_REQUEST="true",
    )
    content = response.content.decode()
    assert response.status_code == 200
    assert "radio a galena" in content
    assert "<html" not in content.lower()


def test_planitos_search_full_page(client, catalog):
    response = client.get(reverse("catalog:planitos"), {"q": "radio"})
    content = response.content.decode()
    assert response.status_code == 200
    assert "<html" in content.lower()
    assert "radio a galena" in content


def test_comics_search(client, catalog):
    response = client.get(
        reverse("catalog:comics"),
        {"q": "globo"},
        HTTP_HX_REQUEST="true",
    )
    content = response.content.decode()
    assert response.status_code == 200
    assert "El globo" in content
    assert "Lúpin" in content


def test_issue_list(client, catalog):
    response = client.get(reverse("catalog:issue_list"))
    assert response.status_code == 200
    assert "Número" in response.content.decode()


def test_issue_detail_shows_fallback_for_blank_comic_title(client, db):
    issue = Issue.objects.create(number=2)
    character = Character.objects.create(name="Lúpin")
    Comic.objects.create(issue=issue, character=character, title="", position=1)

    response = client.get(reverse("catalog:issue_detail", args=[issue.number]))
    assert "(sin título)" in response.content.decode()


def test_issue_detail_orders_comics_by_position(client, db):
    issue = Issue.objects.create(number=3)
    character = Character.objects.create(name="Lúpin")
    Comic.objects.create(
        issue=issue, character=character, title="Segunda", position=2
    )
    Comic.objects.create(
        issue=issue, character=character, title="Primera", position=1
    )

    response = client.get(reverse("catalog:issue_detail", args=[issue.number]))
    content = response.content.decode()
    assert content.index("Primera") < content.index("Segunda")
