import pytest
from django.urls import reverse
from rest_framework import status

from accounts.models import Developer
from accounts.tests.factories import DeveloperFactory


@pytest.fixture
def register_url():
    return reverse("accounts:register")


@pytest.fixture
def valid_data():
    return {"email": "test@example.com", "password": "mdp-securise-123"}


@pytest.mark.django_db
def test_register_returns_201_with_id_and_email(api_client, register_url, valid_data):
    response = api_client.post(register_url, valid_data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    developer = Developer.objects.get(email=valid_data["email"])
    assert response.json() == {"id": developer.id, "email": valid_data["email"]}


@pytest.mark.django_db
def test_register_response_does_not_contain_password(api_client, register_url, valid_data):
    response = api_client.post(register_url, valid_data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert "password" not in response.json()


@pytest.mark.django_db
def test_register_hashes_password(api_client, register_url, valid_data):
    response = api_client.post(register_url, valid_data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    developer = Developer.objects.get(email=valid_data["email"])
    assert developer.password != valid_data["password"]
    assert developer.check_password(valid_data["password"]) is True


@pytest.mark.django_db
@pytest.mark.parametrize(
    "weak_password",
    [
        "court1",  # MinimumLengthValidator (< 8 caractères)
        "48291736504",  # NumericPasswordValidator
        "password",  # CommonPasswordValidator
    ],
)
def test_register_rejects_weak_password(api_client, register_url, valid_data, weak_password):
    data = {**valid_data, "password": weak_password}

    response = api_client.post(register_url, data, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not Developer.objects.filter(email=data["email"]).exists()


@pytest.mark.django_db
def test_register_rejects_already_used_email(api_client, register_url, valid_data):
    DeveloperFactory(email=valid_data["email"])

    response = api_client.post(register_url, valid_data, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert Developer.objects.filter(email=valid_data["email"]).count() == 1


@pytest.mark.django_db
def test_register_ignores_is_staff_and_is_superuser(api_client, register_url, valid_data):
    data = {**valid_data, "is_staff": True, "is_superuser": True}

    response = api_client.post(register_url, data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    developer = Developer.objects.get(email=data["email"])
    assert developer.is_staff is False
    assert developer.is_superuser is False


def test_register_get_returns_405(api_client, register_url):
    response = api_client.get(register_url)

    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
