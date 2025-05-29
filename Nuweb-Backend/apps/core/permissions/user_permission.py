from rest_framework import permissions

class IsOwnProfileOrAdmin(permissions.BasePermission):
    """
    Permiso para permitir que un usuario modifique solo su propio perfil,
    o un admin pueda modificar cualquier perfil, incluyendo el campo 'role'.
    """

    def has_object_permission(self, request, view, obj):
        # Admin tiene permiso completo
        if request.user.role == 'admin':
            return True

        # Permitir al usuario modificar su propio perfil
        if request.user == obj:
            return True

        # Denegar acceso en cualquier otro caso
        return False


class UserRolePermission(permissions.BasePermission):
    """
    Permiso específico para la vista CustomUser:
    - Admin: Acceso completo.
    - Usuarios: Solo pueden ver y modificar su propio perfil.
    """

    def has_permission(self, request, view):
        """
        Verifica permisos basados en la acción de la vista.
        """
        # Verificar si la vista pertenece a UserViewSet
        from apps.users.api.views.user_management import UserViewSet

        if not isinstance(view, UserViewSet):
            return True  # Si no es UserViewSet, permitir acceso por defecto

        user = request.user
        if not user or not user.is_authenticated:
            return False

        if view.action == 'list':
            # Solo admin puede listar usuarios
            return user.role == 'admin'

        if view.action in ['retrieve', 'destroy']:
            # Admin puede realizar cualquier acción
            # Usuarios solo pueden acceder o eliminar su propio perfil
            return user.role == 'admin' or user == view.get_object()

        # Denegar acceso para cualquier otra acción
        return False