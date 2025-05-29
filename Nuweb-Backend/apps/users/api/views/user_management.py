from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.core.permissions.user_permission import UserRolePermission, IsOwnProfileOrAdmin
from apps.users.api.serializers.users_serializers import UserSerializer
from apps.users.models import CustomUser

class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet para la gestión de usuarios:
    - Admin: Tiene permisos completos.
    - Usuarios: Pueden ver y modificar solo su propio perfil.
    """
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        """
        Asigna permisos específicos según la acción de la vista.
        """
        # Permisos comunes
        admin_only_permissions = [IsAuthenticated, UserRolePermission]
        user_specific_permissions = [IsAuthenticated, IsOwnProfileOrAdmin]

        # Asignar permisos según la acción
        if self.action == 'list':
            self.permission_classes = admin_only_permissions
        elif self.action in ['retrieve', 'destroy', 'update', 'partial_update']:
            self.permission_classes = user_specific_permissions
        else:
            # Asignar permisos predeterminados
            self.permission_classes = [IsAuthenticated]

        return super().get_permissions()