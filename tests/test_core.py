import json

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_health(client):
    response = client.get(reverse("core:health"))
    assert response.status_code == 200
    assert json.loads(response.content) == {"status": "ok"}


def test_home(client):
    response = client.get(reverse("core:home"))
    assert response.status_code == 200
    assert "Mis Lupins" in response.content.decode()
