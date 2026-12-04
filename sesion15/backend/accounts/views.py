from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from accounts.serializers import ShopTokenObtainPairSerializer, UserSerializer


class LoginView(TokenObtainPairView):
    """POST {username, password} -> {access, refresh, user} or 401."""

    serializer_class = ShopTokenObtainPairSerializer


class MeView(APIView):
    """GET with Authorization: Bearer <access> -> the identity of the logged user."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)
