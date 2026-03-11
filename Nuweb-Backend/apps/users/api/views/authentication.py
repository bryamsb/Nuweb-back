from django.contrib.auth import authenticate, get_user_model

from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.permissions.role_permission import RolePermission
from apps.users.api.serializers.users_serializers import UserSerializer, LoginSerializer


# Vista de registro de usuario
class RegisterUserAPIView(APIView):

    # mantenemos tu lógica de seguridad
    permission_classes = [RolePermission]

    @swagger_auto_schema(
        request_body=UserSerializer,
        responses={
            201: openapi.Response('User created successfully'),
            400: openapi.Response('Validation error')
        }
    )
    def post(self, request, *args, **kwargs):

        serializer = UserSerializer(
            data=request.data,
            context={'request': request}  # mejora del repo
        )

        if serializer.is_valid():
            user = serializer.save()

            return Response(
                {'message': 'User registered successfully'},
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


User = get_user_model()


# Vista de login con JWT
class LoginAPIView(APIView):

    permission_classes = [AllowAny]

    @swagger_auto_schema(
        request_body=LoginSerializer,
        responses={
            200: openapi.Response('Login successful'),
            400: openapi.Response('Invalid credentials')
        }
    )
    def post(self, request, *args, **kwargs):

        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():

            user = authenticate(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )

            if user:

                refresh = RefreshToken.for_user(user)

                # obtener member asociado si existe
                member = getattr(user, 'member', None)

                return Response({

                    'refresh': str(refresh),
                    'access': str(refresh.access_token),

                    'user': user.username,
                    'role': user.role or 'no-role',

                    # datos del member
                    'position': member.position if member else None,
                    'name': member.name if member else None,
                    'last_name': member.last_name if member else None,
                    'info': member.info if member else None,
                    'photo': member.photo or '' if member else '',

                })

            return Response(
                {'detail': 'Invalid credentials'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)