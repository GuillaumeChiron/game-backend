import factory

from accounts.models import Developer

# Mot de passe en clair des comptes créés par DeveloperFactory : la base ne stocke que le hash,
# les tests de connexion en ont besoin pour s'authentifier.
DEFAULT_PASSWORD = "mdp-securise-123"


class DeveloperFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Developer

    email = factory.Sequence(lambda n: f"dev{n}@example.com")
    # factory.django.Password hache la valeur avec make_password() avant l'enregistrement.
    password = factory.django.Password(DEFAULT_PASSWORD)
