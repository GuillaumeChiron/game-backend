import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.tests.factories import DeveloperFactory


@pytest.fixture
def profil_url():
    return reverse("accounts:profil")


def authenticate(client, token):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")


@pytest.mark.django_db
def test_profil_without_token_returns_401(api_client, profil_url):
    response = api_client.get(profil_url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_profil_returns_the_token_owner(api_client, profil_url):
    # Deux comptes : on vérifie qu'on reçoit celui du jeton, pas « un » développeur.
    DeveloperFactory()
    developer = DeveloperFactory()
    authenticate(api_client, RefreshToken.for_user(developer).access_token)

    response = api_client.get(profil_url)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"id": developer.id, "email": developer.email}


def test_profil_with_invalid_token_returns_401(api_client, profil_url):
    authenticate(api_client, "pas-un-jeton")

    response = api_client.get(profil_url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_profil_rejects_refresh_token(api_client, profil_url):
    # Un refresh ne doit pas servir à appeler l'API : seul le jeton d'accès ouvre les portes.
    developer = DeveloperFactory()
    authenticate(api_client, RefreshToken.for_user(developer))

    response = api_client.get(profil_url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_profil_with_token_of_deactivated_account_returns_401(api_client, profil_url):
    # Le jeton a été émis quand le compte était actif, puis le compte est désactivé.
    developer = DeveloperFactory()
    access = RefreshToken.for_user(developer).access_token
    developer.is_active = False
    developer.save()
    authenticate(api_client, access)

    response = api_client.get(profil_url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
