from django.urls import reverse
from rest_framework import status


def test_health_returns_ok(client):
    url = reverse("core:health")
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


def test_health_does_not_require_authentication(client):
    url = reverse("core:health")
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK


def test_health_rejects_post(client):
    url = reverse("core:health")
    response = client.post(url)

    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
