from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied

from apps.area.models import Area
from apps.users.models import CustomUser


class RolePermission(permissions.BasePermission):
    """
    Permiso basado en roles:
    - Admin: Acceso completo.
    - Rol1 y Rol2: Acceso limitado.
    - Sin autenticación: Acceso solo para métodos seguros excepto en vistas restringidas (lista y detalle de usuarios).
    """

    def has_permission(self, request, view):
        # Permitir acceso sin autenticación para métodos seguros (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True

        # Bloquear métodos inseguros si no está autenticado
        if not request.user or not request.user.is_authenticated:
            return False

        # Acceso completo para admin
        if request.user.role == 'admin':
            return True

        # Acceso para 'areas' en métodos inseguros (POST, PUT, DELETE)
        if request.user.role in CustomUser.ROLE_AREA_MAPPING and request.method in ['POST', 'PUT', 'DELETE']:
            return True

        # Denegar acceso a otros roles para métodos inseguros
        return False


class IsRoleAreaOwner(permissions.BasePermission):
    """
    Permiso personalizado para verificar que el usuario tiene el rol adecuado para interactuar con el área.
    Bloquea DELETE solo en el modelo Area, y permite eliminar objetos de otros modelos si el área corresponde.
    """

    def has_permission(self, request, view):
        # Permitir métodos seguros (GET, HEAD, OPTIONS) sin restricciones
        if request.method in permissions.SAFE_METHODS:
            return True

        user = request.user

        # Verificar si el usuario está autenticado
        if not user.is_authenticated:
            return False

        # Si el usuario es admin, permitir todas las acciones
        if user.role == 'admin':
            return True

        # Si el rol es una de las areas, permitir POST, PUT y DELETE
        if user.role in CustomUser.ROLE_AREA_MAPPING and request.method in ['POST', 'PUT', 'DELETE']:
            return True

        # Obtener el nombre del área según el rol del usuario
        area_name = user.get_area_name_by_role()
        if not area_name:
            return False

        # Bloquear DELETE solo para el modelo Area (excepto admin)
        if request.method == 'DELETE' and isinstance(view.get_object(), Area):
            raise PermissionDenied("No tienes permiso para eliminar el modelo Area.")

        # Para PUT y PATCH, permitir solo si el área corresponde
        if request.method in ['PUT', 'PATCH']:
            return self._check_area_permission(view, area_name)

        # Permitir eliminar objetos de otros modelos si el área corresponde
        if request.method == 'DELETE' and user.role != 'admin':
            return self._check_area_permission(view, area_name)

        # Bloquear cualquier otro método no contemplado
        return False

    def _check_area_permission(self, view, area_name):
        """
        Verifica si el área del objeto es la misma que la asignada al rol del usuario.
        """
        area = view.get_object()

        if isinstance(area, Area):
            if area.name != area_name:
                raise PermissionDenied("No tienes permiso para editar este modelo Area.")
        else:
            if area.area != area_name:
                raise PermissionDenied("No tienes permiso para editar este modelo.")

        return True

    def has_object_permission(self, request, view, obj):
        """
        Maneja permisos basados en objetos específicos.
        """
        # Métodos seguros siempre están permitidos
        if request.method in permissions.SAFE_METHODS:
            return True

        user = request.user

        # Permitir todo si el usuario es admin
        if user.role == 'admin':
            return True

        # Permitir POST, PUT y DELETE si el rol es sistemas
        if user.role in CustomUser.ROLE_AREA_MAPPING and request.method in ['POST', 'PUT', 'DELETE']:
            return True

        # Bloquear DELETE en el modelo Area (excepto admin)
        if request.method == 'DELETE' and isinstance(obj, Area):
            raise PermissionDenied("No tienes permiso para eliminar el modelo Area.")

        # Verificar si el área del objeto coincide con el rol del usuario
        return self._check_area_permission(view, user.get_area_name_by_role())

class PositionPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        # Permitir acceso sin autenticación para métodos seguros (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True  # Permitir lectura en otros endpoints sin restricciones

        # Bloquear métodos inseguros si no está autenticado
        if not request.user or not request.user.is_authenticated:
            return False
        # Director tiene acceso completo a métodos inseguros
        if request.user.role_position=='director':
            return True
        if request.user.role_position == 'asesor':
            if view.basename in ['actividad','Area'] or request.path == '/testimony/':
                return False
            return True
        #Subdirector tiene acceso limitado a Area y actividad
        if request.user.role_position == 'subdirector':
            #El subdirector no puede eliminar actividades
            if request.method == 'DELETE' and view.basename == 'actividad':
                return False
            return view.basename in ['Area','actividad']
        return False
    def has_object_permission(self, request, view, obj):
        # Permitir todo si el usuario es director
        if request.user.role_position=='director':
            return True
        #Subdirector solo puede acceder a objetos de Area y actividad
        if request.user.role_position == 'subdirector' and view.basename in ['Area','actividad']:
            #El subdirector no puede eliminar actividades
            if view.basename == 'actividad' and request.method == 'DELETE':
                return False
            return True
        if request.user.role_position == 'asesor':
            if view.basename in ['actividad','Area'] or request.path == '/testimony/':
                return False
            return True
        return False

