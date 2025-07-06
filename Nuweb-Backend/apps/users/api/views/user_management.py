from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.core.permissions.user_permission import UserRolePermission, IsOwnProfileOrAdmin
from apps.users.api.serializers.users_serializers import UserSerializer
from apps.users.models import CustomUser

class UserViewSet(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        """
        Asigna permisos diferentes según la acción (list, retrieve, update, etc.).
        """
        if self.action == 'list':
            # Solo el admin tiene permiso para ver la lista de usuarios
            self.permission_classes = [IsAuthenticated, UserRolePermission]
        elif self.action == 'retrieve':
            # El admin puede ver cualquier perfil, pero el usuario solo puede ver su propio perfil
            self.permission_classes = [IsAuthenticated, IsOwnProfileOrAdmin]
        elif self.action == 'destroy':
            # Permite que el admin elimine cualquier usuario, pero el propio usuario solo puede eliminar su cuenta
            self.permission_classes = [IsAuthenticated, IsOwnProfileOrAdmin]
        else:
            # Otros métodos pueden tener permisos adicionales
            self.permission_classes = [IsAuthenticated, IsOwnProfileOrAdmin]

        return super().get_permissions()