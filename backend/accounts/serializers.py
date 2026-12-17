from django.contrib.auth import password_validation
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

from accounts.models import Developer


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Developer
        fields = ["id", "email", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value

    def validate_email(self, value):
        if Developer.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Un compte existe déjà avec cet email")
        return value.lower()


class ProfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Developer
        fields = ["id", "email"]


class SafeTokenRefreshSerializer(TokenRefreshSerializer):
    """Refresh de simplejwt, sans erreur 500 quand le compte a été supprimé.

    simplejwt 5.5.1 relit l'utilisateur du jeton avec `.objects.get()` sans gérer
    `DoesNotExist` : un refresh encore valide d'un compte supprimé lève une exception
    non gérée (500). On la transforme en 401, avec le même message qu'un compte inactif.
    """

    def validate(self, attrs):
        try:
            return super().validate(attrs)
        except Developer.DoesNotExist:
            raise AuthenticationFailed(
                self.error_messages["no_active_account"], "no_active_account"
            ) from None
