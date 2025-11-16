from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied

from apps.area.models import Area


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
            return True  # Permitir lectura en otros endpoints sin restricciones

        # Bloquear métodos inseguros si no está autenticado
        if not request.user or not request.user.is_authenticated:
            return False

        # Admin tiene acceso completo a métodos inseguros
        if request.user.role == 'admin':
            return True



        # Permitir a los usuarios con rol 'sistemas' realizar métodos inseguros (POST, PUT, DELETE)
        if request.user.role == 'sistemas':
            return True



        # Denegar acceso a los demás roles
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

        # Verificar si el usuario está autenticado
        user = request.user
        if not user.is_authenticated:
            return False  # Bloquear métodos inseguros si no está autenticado

        # Si el usuario es admin, permitir todas las acciones
        if user.role == 'admin':
            return True

        # Si el rol es sistemas, permitir POST sin restricciones
        if user.role == 'sistemas' and request.method in ['POST', 'PUT', 'DELETE']:
            return True

        # Obtener el nombre del área según el rol del usuario
        area_name = user.get_area_nombre_by_role()

        # Verificar si el rol tiene un área asignada
        if not area_name:
            return False

        # Bloquear DELETE solo para el modelo Area (excepto admin)
        if request.method == 'DELETE' and isinstance(view.get_object(), Area):
            raise PermissionDenied("No tienes permiso para eliminar el modelo Area.")

        # Para PUT y PATCH, permitir solo si el área corresponde
        if request.method in ['PUT', 'PATCH']:
            area = view.get_object()
            # Verificar si es el modelo Area o no
            if isinstance(area, Area):
                if area.nombre != area_name:
                    raise PermissionDenied("No tienes permiso para editar este modelo Area.")
            else:
                if area.area.nombre != area_name:
                    raise PermissionDenied("No tienes permiso para editar este modelo.")

        # Permitir eliminar objetos de otros modelos si el área corresponde
        if request.method == 'DELETE' and request.user.role != 'admin':
            area = view.get_object()
            if isinstance(area, Area):
                raise PermissionDenied("No tienes permiso para eliminar el modelo Area.")
            if area.area.nombre != area_name:
                raise PermissionDenied("No tienes permiso para eliminar este objeto.")

        # Bloquear cualquier otro método no contemplado
        return False

    def has_object_permission(self, request, view, obj):
        """
        Maneja permisos basados en objetos específicos.
        """
        # Métodos seguros siempre están permitidos
        if request.method in permissions.SAFE_METHODS:
            return True

        # Permitir todo si el usuario es admin
        if request.user.role == 'admin':
            return True

        # Permitir POST si el rol es sistemas
        if request.user.role == 'sistemas' and request.method in ['POST', 'PUT', 'DELETE']:
            return True

        # Bloquear DELETE en el modelo Area (excepto admin)
        if request.method == 'DELETE' and isinstance(obj, Area):
            raise PermissionDenied("No tienes permiso para eliminar el modelo Area.")

        # Permitir PUT/PATCH solo si el área del objeto coincide con el rol del usuario
        user = request.user
        area_name = user.get_area_nombre_by_role()

        # Verificar si el objeto es del modelo Area o no
        if isinstance(obj, Area):
            if obj.nombre != area_name:
                raise PermissionDenied("No tienes permiso para editar este modelo Area.")
        else:
            if hasattr(obj, 'area') and hasattr(obj.area, 'nombre') and obj.area.nombre != area_name:
                raise PermissionDenied("No tienes permiso para editar este modelo.")

        return True




