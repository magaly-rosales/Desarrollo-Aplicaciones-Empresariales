from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.serializers import ShopTokenObtainPairSerializer, UserSerializer


class LoginView(TokenObtainPairView):
    """POST {username, password} -> {access, refresh, user} or 401. Limited by the "login" rate."""

    serializer_class = ShopTokenObtainPairSerializer
    throttle_scope = "login"


class RefreshView(TokenRefreshView):
    """POST {refresh} -> {access, refresh}: the old refresh is blacklisted (rotation)."""

    throttle_scope = "login"


class MeView(APIView):
    """GET with Authorization: Bearer <access> -> the identity of the logged user."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class LogoutView(APIView):
    """POST {refresh}: the refresh token goes to the blacklist, so it cannot renew the session again."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token = RefreshToken(serializer.validated_data["refresh"])
            if str(token["user_id"]) != str(request.user.pk):
                return Response({"detail": "El token no pertenece a este usuario."}, status=status.HTTP_400_BAD_REQUEST)
            token.blacklist()
        except TokenError:
            pass  # already expired or blacklisted: the session is closed anyway
        return Response(status=status.HTTP_205_RESET_CONTENT)
