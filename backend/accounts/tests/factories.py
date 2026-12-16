import factory

from accounts.models import Developer


class DeveloperFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Developer

    email = factory.Sequence(lambda n: f"dev{n}@example.com")
    # factory.django.Password hache la valeur avec make_password() avant l'enregistrement.
    password = factory.django.Password("mdp-securise-123")
