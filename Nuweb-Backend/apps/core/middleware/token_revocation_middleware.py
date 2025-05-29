from django.utils.deprecation import MiddlewareMixin
from rest_framework.exceptions import AuthenticationFailed

from apps.core.models.RevokedToken import RevokedToken


class TokenRevocationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        auth = request.headers.get('Authorization', None)
        if auth and auth.startswith('Bearer '):
            token = auth.split(' ')[1]

            # Validar si el token ha sido revocado
            if RevokedToken.objects.filter(token=token).exists():
                raise AuthenticationFailed("Token has been revoked")

        # Si el access token ha expirado, el middleware no lo bloquea,
        # pero el frontend será el encargado de hacer la renovación con el refresh token.
