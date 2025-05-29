from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.permissions.role_permission import RolePermission
from apps.users.api.serializers.users_serializers import UserSerializer, LoginSerializer


# Vista de registro de usuario
class RegisterUserAPIView(APIView):
    #permission_classes = [AllowAny]
    permission_classes = [RolePermission]

    def post(self, request, *args, **kwargs):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user = serializer.save()
                return Response(
                    {'message': 'User registered successfully'},
                    status=status.HTTP_201_CREATED
                )
            except Exception as e:
                return Response(
                    {'detail': f'Error creating user: {str(e)}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Vista de login con JWT
class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']

            # Autenticar usuario
            user = authenticate(username=username, password=password)
            if user:
                if user.is_active:  # Verificar si el usuario está activo
                    refresh = RefreshToken.for_user(user)
                    return Response({
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                    }, status=status.HTTP_200_OK)
                else:
                    return Response(
                        {'detail': 'Account is disabled.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            return Response(
                {'detail': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)