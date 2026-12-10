import pytest
from django.db import IntegrityError

from accounts.models import Developer


@pytest.mark.django_db
def test_create_user_is_not_staff_nor_superuser():
    user = Developer.objects.create_user(email="test@email.com", password="test123")

    assert user.is_active is True
    assert user.is_staff is False
    assert user.is_superuser is False


@pytest.mark.django_db
def test_create_user_normalizes_email_domain():
    user = Developer.objects.create_user(email="Bob@EXAMPLE.com", password="test123")

    assert user.email == "Bob@example.com"


@pytest.mark.django_db
def test_create_user_hashes_password():
    user = Developer.objects.create_user(email="bob@example.com", password="test123")

    assert user.password != "test123"
    assert user.check_password("test123") is True
    assert user.check_password("secret123") is False


@pytest.mark.django_db
@pytest.mark.parametrize("email", [None, ""])
def test_create_user_without_email_raises(email):
    with pytest.raises(ValueError, match="email address"):
        Developer.objects.create_user(email=email, password="test123")


@pytest.mark.django_db
def test_create_user_with_duplicate_email_raises():
    Developer.objects.create_user(email="test@email.com", password="test123")

    with pytest.raises(IntegrityError):
        Developer.objects.create_user(email="test@email.com", password="test123")


@pytest.mark.django_db
def test_create_superuser_is_staff_and_superuser():
    user = Developer.objects.create_superuser(email="test@mail.com", password="test123")

    assert user.is_active is True
    assert user.is_staff is True
    assert user.is_superuser is True


@pytest.mark.django_db
def test_create_superuser_with_is_staff_false_raises():
    with pytest.raises(ValueError, match="is_staff"):
        Developer.objects.create_superuser(
            email="test@mail.com", password="test123", is_staff=False
        )


@pytest.mark.django_db
def test_create_superuser_with_is_superuser_false_raises():
    with pytest.raises(ValueError, match="is_superuser"):
        Developer.objects.create_superuser(
            email="test@mail.com", password="test123", is_superuser=False
        )
