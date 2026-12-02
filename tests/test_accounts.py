import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

Collector = get_user_model()


@pytest.mark.django_db
def test_register_creates_inactive_user(client):
    response = client.post(
        reverse("accounts:register"),
        {
            "username": "nuevo",
            "email": "nuevo@example.com",
            "password1": "una-clave-larga-123",
            "password2": "una-clave-larga-123",
        },
    )
    assert response.status_code == 302
    user = Collector.objects.get(username="nuevo")
    assert user.email == "nuevo@example.com"
    assert user.is_active is False


@pytest.mark.django_db
def test_inactive_user_cannot_login(client):
    Collector.objects.create_user(
        username="pendiente",
        email="pendiente@example.com",
        password="secret1234",
        is_active=False,
    )
    response = client.post(
        reverse("accounts:login"),
        {"username": "pendiente", "password": "secret1234"},
    )
    assert response.status_code == 200
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_collector_email_can_be_null():
    user = Collector.objects.create(username="sinemail", email=None)
    user.set_unusable_password()
    user.save()
    assert user.email is None


@pytest.mark.django_db
def test_active_user_can_login(client):
    Collector.objects.create_user(
        username="activo",
        email="activo@example.com",
        password="secret1234",
    )
    response = client.post(
        reverse("accounts:login"),
        {"username": "activo", "password": "secret1234"},
    )
    assert response.status_code == 302
    assert "_auth_user_id" in client.session
