from django.contrib.auth import get_user_model
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models.RevokedToken import RevokedToken


class LogoutAPIView(APIView):
    permission_classes = [AllowAny]  # Permite acceso sin autenticación

    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get('refresh_token')

        if not refresh_token:
            return Response({'detail': 'Refresh token is required'}, status=400)

        try:
            # Verificar si el refresh token es válido y decodificarlo
            token = RefreshToken(refresh_token)

            # Obtener el usuario asociado al refresh token
            user_id = token.get('user_id')  # Suponiendo que guardas el user_id en el token
            if not user_id:
                return Response({'detail': 'Invalid refresh token'}, status=400)

            # Obtener el usuario del refresh token
            user = get_user_model().objects.get(id=user_id)

            # Revocar el token (guardarlo en la base de datos)
            RevokedToken.objects.create(user=user, token=refresh_token)

            return Response({'message': 'User logged out successfully'}, status=200)

        except Exception:
            return Response({'detail': 'Invalid or expired refresh token'}, status=400)