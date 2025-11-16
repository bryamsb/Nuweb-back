from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.proyects.models import Proyecto, ParticipacionProyecto
from apps.proyects.api.serializers.proyects_serializers import (
    ProyectoSerializer, ParticipacionProyectoSerializer
)
from apps.core.viewsets.core_viewsets import BaseViewSet
from apps.area.models import Area


class ProyectoViewSet(BaseViewSet):
    serializer_class = ProyectoSerializer
    model = Proyecto

    def get_queryset(self):
        """
        Filtra los proyectos para que el usuario solo vea los relacionados con su área.
        """
        user = self.request.user
        qs = self.model.objects.filter(state=True)
        
        # Si el usuario no está autenticado, retornar todos los proyectos activos
        if not user.is_authenticated:
            return qs
        
        # Obtener el nombre del área asociada al rol del usuario
        area_nombre = user.get_area_nombre_by_role()
        
        # Aplicar filtro solo si el rol pertenece al mapeo
        if area_nombre:
            qs = qs.filter(area__nombre=area_nombre)
        
        # Filtros adicionales desde query params
        periodo = self.request.query_params.get('periodo')
        if periodo:
            qs = qs.filter(periodo=periodo)
        
        return qs

    def perform_create(self, serializer):
        """
        Asigna automáticamente el área según el rol del usuario.
        """
        user = self.request.user
        
        # Verificar si el usuario está autenticado
        if not user.is_authenticated:
            from rest_framework import serializers as drf_serializers
            raise drf_serializers.ValidationError("El usuario no está autenticado.")
        
        # Si es administrador, puede especificar el área en el payload
        if getattr(user, "role", None) == "admin":
            provided_area = serializer.validated_data.get("area")

            if provided_area is None:
                raw_area = self.request.data.get("area")
                if raw_area is not None:
                    try:
                        provided_area = Area.objects.get(pk=raw_area)
                    except Area.DoesNotExist:
                        from rest_framework import serializers as drf_serializers
                        raise drf_serializers.ValidationError(f"El área con id '{raw_area}' no existe.")

            if provided_area is None:
                from rest_framework import serializers as drf_serializers
                raise drf_serializers.ValidationError(
                    "Como administrador debes proporcionar el área (id) en el cuerpo de la solicitud."
                )

            serializer.save(area=provided_area)
            return
        
        # Obtener el nombre del área según el rol
        area_nombre = user.get_area_nombre_by_role()
        
        # Si el rol no tiene área asignada, lanzar error
        if not area_nombre:
            from rest_framework import serializers as drf_serializers
            raise drf_serializers.ValidationError("El rol del usuario no tiene un área asignada.")
        
        # Obtener el área
        try:
            area = Area.objects.get(nombre=area_nombre)
        except Area.DoesNotExist:
            from rest_framework import serializers as drf_serializers
            raise drf_serializers.ValidationError(f"El área '{area_nombre}' no existe.")
        
        # Asignar el área automáticamente
        serializer.save(area=area)

    def destroy(self, request, *args, **kwargs):
        """
        Permite eliminar proyectos según el rol del usuario.
        - Admin: Puede eliminar cualquier proyecto.
        - Rol de área: Solo puede eliminar proyectos de su área.
        """
        user = request.user
        
        # Verificar si el usuario está autenticado
        if not user.is_authenticated:
            return Response(
                {"detail": "El usuario no está autenticado."},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Obtener el proyecto
        proyecto = self.get_object()
        
        # Si es administrador, puede eliminar cualquier proyecto
        if getattr(user, "role", None) == "admin":
            proyecto.delete()
            return Response(
                {"detail": "Proyecto eliminado exitosamente."},
                status=status.HTTP_204_NO_CONTENT
            )
        
        # Para roles de área, validar que el proyecto pertenezca a su área
        area_nombre = user.get_area_nombre_by_role()
        
        if not area_nombre:
            return Response(
                {"detail": "El rol del usuario no tiene un área asignada."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Validar que el proyecto pertenezca al área del usuario
        if proyecto.area.nombre != area_nombre:
            return Response(
                {"detail": "No tienes permiso para eliminar proyectos que no pertenecen a tu área."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Eliminar el proyecto
        proyecto.delete()
        return Response(
            {"detail": "Proyecto eliminado exitosamente."},
            status=status.HTTP_204_NO_CONTENT
        )


class ParticipacionProyectoViewSet(viewsets.ModelViewSet):
    serializer_class = ParticipacionProyectoSerializer
    queryset = ParticipacionProyecto.objects.all()

    def get_queryset(self):
        """
        Filtra las participaciones para que el usuario solo vea las de su área.
        Los administradores pueden ver todas las participaciones (activas e inactivas) de todas las áreas.
        Los roles de área pueden ver todas las participaciones (activas e inactivas) pero solo de su área.
        """
        user = self.request.user
        
        # Si el usuario no está autenticado, retornar todas las participaciones activas
        if not user.is_authenticated:
            return self.queryset.filter(estado=True)
        
        # Si es administrador, puede ver todas las participaciones (activas e inactivas) de todas las áreas
        if getattr(user, "role", None) == "admin":
            return self.queryset.all()
        
        # Obtener el nombre del área asociada al rol del usuario
        area_nombre = user.get_area_nombre_by_role()
        
        # Aplicar filtro solo si el rol pertenece al mapeo
        # Los roles de área pueden ver todas las participaciones (activas e inactivas) de su área
        if area_nombre:
            return self.queryset.filter(
                proyecto__area__nombre=area_nombre
            )
        
        # Si no tiene rol o área, devolver todas las participaciones activas
        return self.queryset.filter(estado=True)

    def perform_create(self, serializer):
        """
        Valida que el proyecto pertenezca al área del usuario.
        Los administradores pueden crear participaciones en cualquier proyecto.
        """
        user = self.request.user
        
        # Verificar si el usuario está autenticado
        if not user.is_authenticated:
            from rest_framework import serializers as drf_serializers
            raise drf_serializers.ValidationError("El usuario no está autenticado.")
        
        # Obtener el proyecto del serializer
        proyecto = serializer.validated_data.get('proyecto')
        
        # Si es administrador, puede crear participaciones en cualquier proyecto
        if getattr(user, "role", None) == "admin":
            serializer.save()
            return
        
        # Para roles de área, validar que el proyecto pertenezca a su área
        # Obtener el nombre del área según el rol
        area_nombre = user.get_area_nombre_by_role()
        
        # Si el rol no tiene área asignada, lanzar error
        if not area_nombre:
            from rest_framework import serializers as drf_serializers
            raise drf_serializers.ValidationError("El rol del usuario no tiene un área asignada.")
        
        # Validar que el proyecto pertenezca al área del usuario
        if proyecto.area.nombre != area_nombre:
            from rest_framework import serializers as drf_serializers
            raise drf_serializers.ValidationError(
                f"No tienes permiso para agregar participantes a proyectos que no pertenecen a tu área."
            )
        
        serializer.save()


# Buscar el proyecto por su nombre
class ProyectoDetailByNameView(APIView):
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'nombre',
                openapi.IN_QUERY,
                description="Nombre del proyecto",
                type=openapi.TYPE_STRING,
                required=True
            )
        ],
        responses={200: "Detalle del proyecto"}
    )
    def get(self, request, *args, **kwargs):
        nombre = request.query_params.get('nombre')
        if not nombre:
            return Response({"error": "Parámetro 'nombre' requerido."}, status=status.HTTP_400_BAD_REQUEST)

        # Buscar proyecto con coincidencia exacta primero
        proyecto = Proyecto.objects.filter(nombre=nombre, state=True).first()
        
        # Si no se encuentra, buscar con coincidencia insensible a mayúsculas
        if not proyecto:
            proyecto = Proyecto.objects.filter(nombre__iexact=nombre, state=True).first()
        
        # Si aún no se encuentra, buscar coincidencia parcial
        if not proyecto:
            proyecto = Proyecto.objects.filter(nombre__icontains=nombre, state=True).first()

        if not proyecto:
            return Response({"error": f"No se encontró el proyecto '{nombre}'."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProyectoSerializer(proyecto)
        return Response(serializer.data)


# Lista proyectos por área
class ProyectoListByAreaView(APIView):
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'area_id',
                openapi.IN_QUERY,
                description="ID del área",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ],
        responses={200: "Lista de proyectos del área"}
    )
    def get(self, request, *args, **kwargs):
        area_id = request.query_params.get('area_id')
        if not area_id:
            return Response({"error": "Parámetro 'area_id' requerido."}, status=status.HTTP_400_BAD_REQUEST)

        # Validar que el area_id sea un número válido
        try:
            area_id = int(area_id)
        except ValueError:
            return Response({"error": "El parámetro 'area_id' debe ser un número entero."}, status=status.HTTP_400_BAD_REQUEST)

        # Verificar que el área exista
        from apps.area.models import Area
        try:
            area = Area.objects.get(id=area_id)
        except Area.DoesNotExist:
            return Response({"error": f"El área con ID {area_id} no existe."}, status=status.HTTP_404_NOT_FOUND)

        # Obtener proyectos activos del área
        proyectos = Proyecto.objects.filter(area_id=area_id, state=True)
        serializer = ProyectoSerializer(proyectos, many=True)
        
        # Retornar lista vacía si no hay proyectos, pero con status 200
        return Response(serializer.data, status=status.HTTP_200_OK)
