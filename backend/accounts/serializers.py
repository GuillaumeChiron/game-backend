from django.contrib.auth import password_validation
from rest_framework import serializers

from accounts.models import Developer


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Developer
        fields = ["id", "email", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value
