from rest_framework import permissions

class IsOwnProfileOrAdmin(permissions.BasePermission):
    """
    Permiso para permitir que un usuario modifique solo su propio perfil,
    o un admin pueda modificar cualquier perfil, incluyendo el campo 'role'.
    """

    def has_object_permission(self, request, view, obj):
        # Si el usuario es admin (verificando el campo `role`)
        if request.user.role == 'admin':
            return True

        # Si el usuario está editando su propio perfil, permite la modificación
        if request.user == obj:
            return True

        # De lo contrario, denegar el acceso
        return False


class UserRolePermission(permissions.BasePermission):
    """
    Permiso específico para la vista CustomUser.
    - Admin: Acceso completo.
    - Usuarios: Solo pueden ver y modificar su propio perfil.
    """

    def has_permission(self, request, view):
        # Si estamos en la vista de CustomUser (esto es redundante pero explícito)
        from apps.users.api.views.user_management import UserViewSet
        if isinstance(view, UserViewSet):
            if view.action == 'list':
                # Solo el admin puede ver la lista de usuarios
                return request.user and request.user.is_authenticated and request.user.role == 'admin'
            if view.action == 'retrieve':
                # Admin puede ver cualquier perfil, pero el usuario solo su propio perfil
                return request.user and request.user.is_authenticated and (
                    request.user.role == 'admin' or request.user == view.get_object()
                )
            if view.action == 'destroy':
                # Admin puede eliminar cualquier usuario, pero un usuario solo puede eliminar su cuenta
                return request.user and request.user.is_authenticated and (
                    request.user.role == 'admin' or request.user == view.get_object()
                )
            return False
        return True