from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from apps.core.models.RevokedToken import RevokedToken
from django.contrib.auth import get_user_model

CustomUser = get_user_model()

CustomUser = get_user_model()


class RefreshTokenAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get('refresh_token')

        if not refresh_token:
            return Response({'detail': 'Refresh token is required'}, status=400)

        # Verificar si el refresh token ha sido revocado
        if RevokedToken.objects.filter(token=refresh_token).exists():
            return Response({'detail': 'Token has been revoked'}, status=400)

        try:
            # Crear el objeto RefreshToken para validar el token
            refresh = RefreshToken(refresh_token)

            # Extraer el user_id del payload
            user_id = refresh.payload.get('user_id')

            # Verificar si el usuario existe
            user = CustomUser.objects.get(id=user_id)

            # If everything is correct, return the new access token
            return Response({
                'access': str(refresh.access_token),
            })
        except CustomUser.DoesNotExist:
            return Response({'detail': 'User not found'}, status=400)
        except Exception as e:
            print(f"Error with token: {str(e)}")  # Logging para depuración
            return Response({'detail': 'Invalid refresh token'}, status=400)