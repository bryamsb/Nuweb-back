# apps/testimony/api/views/testimony_viewsets.py
from rest_framework import viewsets, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied

from apps.testimony.models import Testimonio
from apps.testimony.api.serializers.testimony_serializers import TestimonioSerializer
from apps.area.models import Area


class TestimonioViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de testimonios con control de acceso basado en roles y áreas.
    - Admin: Acceso completo a todos los testimonios
    - Roles de área: Solo pueden ver/crear/editar testimonios de su área
    - No autenticados: Solo lectura de testimonios activos
    """
    serializer_class = TestimonioSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """
        Filtra los testimonios según el rol del usuario:
        - Admin: Ve todos los testimonios (activos e inactivos para operaciones de edición)
        - Roles de área: Solo ven testimonios de su área
        - No autenticados: Solo testimonios activos
        """
        user = self.request.user
        
        # Para operaciones de actualización/eliminación, permitir acceso a todos los testimonios
        # Para listado y consulta, solo mostrar activos
        if self.action in ['update', 'partial_update', 'destroy']:
            qs = Testimonio.objects.all()
        else:
            qs = Testimonio.objects.filter(state=True)
        
        # Si el usuario no está autenticado, retornar todos los testimonios activos (sin filtro de área)
        if not user.is_authenticated:
            # Aplicar filtros de query params si existen
            return self._apply_query_filters(qs)
        
        # Si es administrador, puede ver todos los testimonios
        if getattr(user, "role", None) == "admin":
            return self._apply_query_filters(qs)
        
        # Para roles de área, filtrar por su área asignada
        area_nombre = user.get_area_nombre_by_role()
        if area_nombre:
            qs = qs.filter(area__nombre=area_nombre)
        
        return self._apply_query_filters(qs)
    
    def _apply_query_filters(self, qs):
        """Aplica filtros opcionales desde query parameters"""
        area_id = self.request.query_params.get('area') or self.request.query_params.get('area_id')
        area_nombre = self.request.query_params.get('area_nombre')
        period = self.request.query_params.get('periodo') or self.request.query_params.get('period')
        degree = self.request.query_params.get('grado') or self.request.query_params.get('degree')

        if area_id:
            qs = qs.filter(area_id=area_id)
        if area_nombre:
            qs = qs.filter(area__nombre__iexact=area_nombre)
        if period:
            qs = qs.filter(periodo=period)
        if degree:
            qs = qs.filter(grado=degree)

        return qs.order_by('id')

    # Respuestas con el mismo formato "message" que tenías
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({'message': 'Testimony Filter success', 'testimony': serializer.data}, status=status.HTTP_200_OK)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({'message': 'Objeto consultado', 'data': serializer.data}, status=status.HTTP_200_OK)

    def perform_create(self, serializer):
        """
        Crea un testimonio asignando automáticamente el área según el rol del usuario.
        - Admin: Puede especificar el área en el payload
        - Roles de área: Se asigna automáticamente su área
        """
        user = self.request.user
        
        # Verificar si el usuario está autenticado
        if not user.is_authenticated:
            raise ValidationError("El usuario no está autenticado.")
        
        # Si es administrador, puede especificar el área en el payload
        if getattr(user, "role", None) == "admin":
            provided_area = serializer.validated_data.get("area")
            
            if provided_area is None:
                raw_area = self.request.data.get("area")
                if raw_area is not None:
                    try:
                        provided_area = Area.objects.get(pk=raw_area)
                    except Area.DoesNotExist:
                        raise ValidationError(f"El área con id '{raw_area}' no existe.")
            
            if provided_area is None:
                raise ValidationError(
                    "Como administrador debes proporcionar el área (id) en el cuerpo de la solicitud."
                )
            
            serializer.save(area=provided_area)
            return
        
        # Para roles de área, asignar automáticamente su área
        area_nombre = user.get_area_nombre_by_role()
        if not area_nombre:
            raise ValidationError("El rol del usuario no tiene un área asignada.")
        
        # Obtener el área
        try:
            area = Area.objects.get(nombre=area_nombre)
        except Area.DoesNotExist:
            raise ValidationError(f"El área '{area_nombre}' no existe.")
        
        # Asignar el área automáticamente
        serializer.save(area=area)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({'message': 'Creado exitosamente', 'data': serializer.data}, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        """
        Valida permisos antes de actualizar un testimonio.
        - Admin: Puede actualizar cualquier testimonio
        - Roles de área: Solo pueden actualizar testimonios de su área
        """
        instance = serializer.instance
        user = self.request.user
        
        if not user.is_authenticated:
            raise PermissionDenied("El usuario no está autenticado.")
        
        # Admin puede actualizar cualquier testimonio
        if getattr(user, "role", None) == "admin":
            # Si es admin y quiere cambiar el área, validar que existe
            if 'area' in serializer.validated_data:
                area = serializer.validated_data['area']
                if not Area.objects.filter(pk=area.pk).exists():
                    raise ValidationError(f"El área con id '{area.pk}' no existe.")
            serializer.save()
            return
        
        # Roles de área solo pueden actualizar testimonios de su área
        area_nombre = user.get_area_nombre_by_role()
        if not area_nombre:
            raise PermissionDenied("El rol del usuario no tiene un área asignada.")
        
        # Verificar que el testimonio pertenece al área del usuario
        if instance.area.nombre != area_nombre:
            raise PermissionDenied("No tienes permiso para editar testimonios que no pertenecen a tu área.")
        
        # No permitir cambiar el área a un testimonio que no es del área del usuario
        if 'area' in serializer.validated_data:
            new_area = serializer.validated_data['area']
            if new_area.nombre != area_nombre:
                raise PermissionDenied("No puedes cambiar el área del testimonio a una que no pertenece a tu área.")
        
        serializer.save()
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response({'message': 'Actualización exitosa', 'data': serializer.data}, status=status.HTTP_200_OK)
    
    def perform_destroy(self, instance):
        """
        Valida permisos antes de eliminar un testimonio.
        - Admin: Puede eliminar cualquier testimonio
        - Roles de área: Solo pueden eliminar testimonios de su área
        """
        user = self.request.user
        
        if not user.is_authenticated:
            raise PermissionDenied("El usuario no está autenticado.")
        
        # Admin puede eliminar cualquier testimonio
        if getattr(user, "role", None) == "admin":
            instance.state = False
            instance.save()
            return
        
        # Roles de área solo pueden eliminar testimonios de su área
        area_nombre = user.get_area_nombre_by_role()
        if not area_nombre:
            raise PermissionDenied("El rol del usuario no tiene un área asignada.")
        
        # Verificar que el testimonio pertenece al área del usuario
        if instance.area.nombre != area_nombre:
            raise PermissionDenied("No tienes permiso para eliminar testimonios que no pertenecen a tu área.")
        
        # Soft delete
        instance.state = False
        instance.save()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({'message': 'Eliminado exitoso'}, status=status.HTTP_204_NO_CONTENT)


# Si aún tienes imports antiguos en algún lugar, puedes dejar estos alias opcionales:
TestimonioAPIView = TestimonioViewSet
TestimonyAPIView = TestimonioViewSet
