"""Casse des emails : un même email, quelle que soit sa casse, désigne un seul compte."""

import pytest
from django.urls import reverse
from rest_framework import status

from accounts.models import Developer
from accounts.tests.factories import DEFAULT_PASSWORD, DeveloperFactory


@pytest.fixture
def register_url():
    return reverse("accounts:register")


@pytest.fixture
def login_url():
    return reverse("accounts:login")


# --- Inscription ---


@pytest.mark.django_db
def test_register_stores_email_in_lowercase(api_client, register_url):
    data = {"email": "Test@Exemple.FR", "password": DEFAULT_PASSWORD}

    response = api_client.post(register_url, data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["email"] == "test@exemple.fr"
    assert Developer.objects.get().email == "test@exemple.fr"


@pytest.mark.django_db
def test_register_rejects_email_differing_only_by_case(api_client, register_url):
    DeveloperFactory(email="test@exemple.fr")
    data = {"email": "TEST@exemple.fr", "password": DEFAULT_PASSWORD}

    response = api_client.post(register_url, data, format="json")

    # 400 et non 500 : le doublon doit être détecté par la validation, pas par la base.
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "email" in response.json()
    assert Developer.objects.filter(email__iexact="test@exemple.fr").count() == 1


# --- Connexion ---


@pytest.mark.django_db
def test_login_is_case_insensitive(api_client, register_url, login_url):
    api_client.post(
        register_url, {"email": "test@exemple.fr", "password": DEFAULT_PASSWORD}, format="json"
    )

    response = api_client.post(
        login_url, {"email": "TEST@EXEMPLE.FR", "password": DEFAULT_PASSWORD}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    assert set(response.json()) == {"access", "refresh"}


# --- Backend d'authentification, testé directement (sans passer par l'API) ---
# Import dans les tests : tant que la classe n'existe pas, seuls ces tests échouent,
# pas tout le fichier.


@pytest.mark.django_db
def test_backend_authenticates_regardless_of_case():
    from accounts.backends import CaseInsensitiveEmailBackend

    developer = DeveloperFactory(email="test@exemple.fr")

    user = CaseInsensitiveEmailBackend().authenticate(
        request=None, username="Test@Exemple.FR", password=DEFAULT_PASSWORD
    )

    assert user == developer


@pytest.mark.django_db
def test_backend_rejects_inactive_account():
    from accounts.backends import CaseInsensitiveEmailBackend

    DeveloperFactory(email="test@exemple.fr", is_active=False)

    # Bon mot de passe : seul is_active doit provoquer le refus.
    user = CaseInsensitiveEmailBackend().authenticate(
        request=None, username="test@exemple.fr", password=DEFAULT_PASSWORD
    )

    assert user is None


@pytest.mark.django_db
def test_backend_rejects_wrong_password():
    from accounts.backends import CaseInsensitiveEmailBackend

    DeveloperFactory(email="test@exemple.fr")

    user = CaseInsensitiveEmailBackend().authenticate(
        request=None, username="TEST@exemple.fr", password="mauvais-mdp-456"
    )

    assert user is None


@pytest.mark.django_db
def test_backend_returns_none_for_unknown_email():
    from accounts.backends import CaseInsensitiveEmailBackend

    user = CaseInsensitiveEmailBackend().authenticate(
        request=None, username="inconnu@exemple.fr", password=DEFAULT_PASSWORD
    )

    assert user is None
