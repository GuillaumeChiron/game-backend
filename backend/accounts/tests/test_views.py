import pytest
from django.urls import reverse
from rest_framework import status

from accounts.models import Developer


@pytest.fixture
def register_url():
    return reverse("accounts:register")


@pytest.fixture
def valid_data():
    return {"email": "test@example.com", "password": "mdp-securise-123"}


@pytest.mark.django_db
def test_register_returns_201_with_id_and_email(api_client, register_url, valid_data):
    url = register_url
    data = valid_data
    response = api_client.post(url, data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    developer = Developer.objects.get(email=data["email"])
    assert response.json() == {"id": developer.id, "email": data["email"]}


@pytest.mark.django_db
def test_register_response_does_not_contain_password(
    api_client, register_url, valid_data
):
    url = register_url
    data = valid_data
    response = api_client.post(url, data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert "password" not in response.json()
