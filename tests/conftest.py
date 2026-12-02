import pytest
from django.contrib.auth import get_user_model

from apps.catalog.models import Issue


@pytest.fixture
def collector(db):
    return get_user_model().objects.create_user(
        username="tester",
        email="tester@example.com",
        password="secret1234",
    )


@pytest.fixture
def issue(db):
    return Issue.objects.create(number=1)
