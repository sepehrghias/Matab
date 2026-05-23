from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.authtoken.models import Token

from .serializers import RegisterSerializer


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # ساخت توکن برای کاربر جدید
        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            "username": user.username,
            "email": user.email,
            "token": token.key
        }, status=status.HTTP_201_CREATED)

class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # حذف توکن جاری
        try:
            request.user.auth_token.delete()
        except:
            pass
        return Response({"detail": "با موفقیت خارج شدید."}, status=status.HTTP_200_OK)