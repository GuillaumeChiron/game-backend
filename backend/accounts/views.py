from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import ProfilSerializer, RegisterSerializer
from accounts.services import register_developer


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        developer = register_developer(email=data["email"], password=data["password"])

        return Response(RegisterSerializer(developer).data, status=status.HTTP_201_CREATED)


class ProfilView(APIView):
    def get(self, request):
        profil = request.user
        return Response(ProfilSerializer(profil).data, status=status.HTTP_200_OK)
