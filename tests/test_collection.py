import pytest
from django.urls import reverse

from apps.catalog.models import Issue
from apps.collection.models import CollectionItem
from apps.collection.services import (
    build_collection_years,
    collection_stats,
    issue_year,
)


def test_issue_year_mapping():
    assert issue_year(1) == 1966
    assert issue_year(15) == 1966
    assert issue_year(16) == 1967
    assert issue_year(27) == 1967
    assert issue_year(28) == 1968
    assert issue_year(499) == 2007


def test_build_collection_years(db):
    issues = [Issue.objects.create(number=n) for n in range(1, 29)]
    years = build_collection_years(issues, {})
    assert years[0]["year"] == 1966
    assert years[0]["columns"] == 15
    assert years[1]["year"] == 1967
    assert len(years[1]["cells"]) == 12
    assert years[2]["year"] == 1968


@pytest.mark.django_db
def test_collection_stats(db, collector):
    issues = [Issue.objects.create(number=n) for n in (1, 2, 3)]
    CollectionItem.objects.create(
        collector=collector,
        issue=issues[0],
        state=CollectionItem.State.OWNED,
    )
    CollectionItem.objects.create(
        collector=collector,
        issue=issues[1],
        state=CollectionItem.State.DUPLICATED,
    )
    stats = collection_stats(collector)
    assert stats.in_possession == 2
    assert stats.duplicated == 1
    assert stats.missing == 497
    assert stats.percent == 0.4


def test_collection_requires_login(client):
    response = client.get(reverse("collection:index"))
    assert response.status_code == 302
    assert reverse("accounts:login") in response.url


def test_collection_page(client, collector, issue):
    client.force_login(collector)
    response = client.get(reverse("collection:index"))
    assert response.status_code == 200
    assert f'id="issue-{issue.number}"' in response.content.decode()


def test_panel_returns_detail_partial(client, collector, issue):
    client.force_login(collector)
    response = client.get(
        reverse("collection:panel", args=[issue.number]),
        HTTP_HX_REQUEST="true",
    )
    content = response.content.decode()
    assert response.status_code == 200
    assert "Planitos y notas" in content
    assert "<html" not in content.lower()


def test_panel_requires_login(client, issue):
    response = client.get(reverse("collection:panel", args=[issue.number]))
    assert response.status_code == 302
    assert reverse("accounts:login") in response.url


def test_toggle_cycle(client, collector, issue):
    client.force_login(collector)
    url = reverse("collection:toggle", args=[issue.number])

    response = client.post(url, HTTP_HX_REQUEST="true")
    assert response.status_code == 200
    item = CollectionItem.objects.get(collector=collector, issue=issue)
    assert item.state == CollectionItem.State.OWNED
    assert b"collection-stats" in response.content

    response = client.post(url, HTTP_HX_REQUEST="true")
    item.refresh_from_db()
    assert item.state == CollectionItem.State.DUPLICATED

    response = client.post(url, HTTP_HX_REQUEST="true")
    assert not CollectionItem.objects.filter(collector=collector, issue=issue).exists()
    assert b"collection-stats" in response.content


def test_toggle_requires_login_htmx(client, issue):
    response = client.post(
        reverse("collection:toggle", args=[issue.number]),
        HTTP_HX_REQUEST="true",
    )
    assert response.status_code == 401
    assert response["HX-Redirect"] == reverse("accounts:login")
