import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from accounts.tests.factories import DEFAULT_PASSWORD, DeveloperFactory


@pytest.fixture
def login_url():
    return reverse("accounts:login")


@pytest.fixture
def refresh_url():
    return reverse("accounts:token_refresh")


@pytest.fixture
def developer():
    return DeveloperFactory()


# --- Login ---


@pytest.mark.django_db
def test_login_returns_access_and_refresh_tokens(api_client, login_url, developer):
    response = api_client.post(
        login_url, {"email": developer.email, "password": DEFAULT_PASSWORD}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    assert set(response.json()) == {"access", "refresh"}


@pytest.mark.django_db
def test_login_with_wrong_password_returns_401(api_client, login_url, developer):
    response = api_client.post(
        login_url, {"email": developer.email, "password": "mauvais-mdp-456"}, format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "access" not in response.json()


@pytest.mark.django_db
def test_login_unknown_email_and_wrong_password_give_same_response(
    api_client, login_url, developer
):
    # Anti-énumération : on ne doit pas pouvoir deviner si un email est inscrit.
    wrong_password = api_client.post(
        login_url, {"email": developer.email, "password": "mauvais-mdp-456"}, format="json"
    )
    unknown_email = api_client.post(
        login_url, {"email": "inconnu@example.com", "password": DEFAULT_PASSWORD}, format="json"
    )

    assert unknown_email.status_code == status.HTTP_401_UNAUTHORIZED
    assert unknown_email.status_code == wrong_password.status_code
    assert unknown_email.json() == wrong_password.json()


@pytest.mark.django_db
def test_login_inactive_account_returns_401(api_client, login_url):
    developer = DeveloperFactory(is_active=False)

    response = api_client.post(
        login_url, {"email": developer.email, "password": DEFAULT_PASSWORD}, format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "access" not in response.json()


@pytest.mark.django_db
@pytest.mark.parametrize("missing_field", ["email", "password"])
def test_login_with_missing_field_returns_400(api_client, login_url, developer, missing_field):
    data = {"email": developer.email, "password": DEFAULT_PASSWORD}
    del data[missing_field]

    response = api_client.post(login_url, data, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert missing_field in response.json()


# --- Refresh ---


@pytest.mark.django_db
def test_refresh_returns_new_access_token(api_client, refresh_url, developer):
    refresh = RefreshToken.for_user(developer)

    response = api_client.post(refresh_url, {"refresh": str(refresh)}, format="json")

    assert response.status_code == status.HTTP_200_OK
    # Le nouveau jeton d'accès est valide et appartient bien à ce développeur.
    new_access = AccessToken(response.json()["access"])
    assert str(new_access["user_id"]) == str(developer.id)


@pytest.mark.django_db
def test_refresh_rejects_access_token(api_client, refresh_url, developer):
    # Un jeton d'accès ne doit pas servir de refresh : les deux types ne sont pas interchangeables.
    access = RefreshToken.for_user(developer).access_token

    response = api_client.post(refresh_url, {"refresh": str(access)}, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "access" not in response.json()


def test_refresh_rejects_invalid_token(api_client, refresh_url):
    response = api_client.post(refresh_url, {"refresh": "pas-un-jeton"}, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_refresh_of_deleted_account_returns_401(api_client, refresh_url, developer):
    # Le compte est supprimé alors que son refresh est encore valide (7 jours).
    refresh = RefreshToken.for_user(developer)
    developer.delete()

    response = api_client.post(refresh_url, {"refresh": str(refresh)}, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "access" not in response.json()
