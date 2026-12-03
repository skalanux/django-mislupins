import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.catalog.models import Character, Comic, Issue, Schematic
from apps.catalog.services import get_issue_detail_context
from apps.catalog.templatetags import cover_tags
from apps.collection.models import CollectionItem

Collector = get_user_model()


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


@pytest.mark.django_db
def test_issue_detail_hides_collections_from_anonymous(client):
    issue = Issue.objects.create(number=4)
    owner = Collector.objects.create_user(
        username="duenio", email="duenio@example.com", password="secret1234"
    )
    CollectionItem.objects.create(
        collector=owner,
        issue=issue,
        state=CollectionItem.State.DUPLICATED,
    )

    response = client.get(reverse("catalog:issue_detail", args=[issue.number]))
    content = response.content.decode()
    assert "duenio" not in content
    assert "Ingresá" in content


@pytest.mark.django_db
def test_issue_detail_filters_hidden_collections(client):
    issue = Issue.objects.create(number=5)
    viewer = Collector.objects.create_user(
        username="viewer", email="viewer@example.com", password="secret1234"
    )
    visible = Collector.objects.create_user(
        username="visible", email="visible@example.com", password="secret1234"
    )
    hidden = Collector.objects.create_user(
        username="oculto",
        email="oculto@example.com",
        password="secret1234",
        show_collection=False,
    )
    for collector in (visible, hidden):
        CollectionItem.objects.create(
            collector=collector,
            issue=issue,
            state=CollectionItem.State.DUPLICATED,
        )

    client.force_login(viewer)
    response = client.get(reverse("catalog:issue_detail", args=[issue.number]))
    content = response.content.decode()
    assert "visible" in content
    assert "oculto" not in content


def test_issue_cover_url_falls_back_when_manifest_entry_is_missing(
    monkeypatch, issue
):
    issue.cover_filename = "1.gif"

    def fake_static(path):
        if path == "covers/1.gif":
            raise ValueError("missing manifest entry")
        return f"/static/{path}"

    monkeypatch.setattr(cover_tags, "static", fake_static)
    assert cover_tags.issue_cover_url(issue) == "/static/img/sintapa.gif"


@pytest.mark.django_db
def test_issue_detail_context_excludes_viewer_from_collection_lists():
    issue = Issue.objects.create(number=6)
    viewer = Collector.objects.create_user(
        username="viewer", email="viewer@example.com", password="secret1234"
    )
    CollectionItem.objects.create(
        collector=viewer,
        issue=issue,
        state=CollectionItem.State.DUPLICATED,
    )

    context = get_issue_detail_context(viewer, issue)

    assert viewer not in context["owners"]
    assert viewer not in context["seekers"]
