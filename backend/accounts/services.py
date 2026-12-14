from accounts.models import Developer


def register_developer(*, email, password):
    return Developer.objects.create_user(email=email, password=password)
