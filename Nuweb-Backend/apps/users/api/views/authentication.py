from django.contrib.auth import authenticate, get_user_model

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
            user = serializer.save()
            return Response({'message': 'User registered successfully'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


User = get_user_model()

# Vista de login con JWT
class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(username=serializer.validated_data['username'],
                                password=serializer.validated_data['password'])
            if user:
                user = User.objects.get(id=user.id)
                # Generar los tokens de acceso y refresco
                refresh = RefreshToken.for_user(user)
                return Response({
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                    'user': user.username,
                    'role': user.role or 'no-role',
                })
            return Response({'detail': 'Invalid credentials'}, status=400)
        return Response(serializer.errors, status=400)
