from rest_framework.views import APIView
from apps.area.models import Area
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404

from apps.area.api.serializers.areas_serializers import *
from apps.core.viewsets.core_viewsets import BaseViewSet
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


# Vista de todas las Areas
class AreaViewSet(BaseViewSet):
    serializer_class = AreaSerializer
    model = Area

    def destroy(self, request, *args, **kwargs):
        """
        Sobreescribe el metodo destroy para impedir la eliminación de un modelo Area.
        """
        # Si intentan eliminar, devolver un error de 'no permitido'
        return Response(
            {'detail': 'No tienes permiso para eliminar el área.'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def get_queryset(self):
        """
        Filtra las áreas para que el usuario solo vea las relacionadas con su rol.
        """
        user = self.request.user

        # Si el usuario no está autenticado, retornar todas las áreas
        if not user.is_authenticated:
            return self.model.objects.all()

        # Obtener el nombre del área asociada al rol del usuario
        area_nombre = user.get_area_nombre_by_role()

        # Aplicar filtro solo si el rol pertenece al mapeo
        if area_nombre:  # Ya se verifica en el método del modelo
            return self.model.objects.filter(nombre=area_nombre)

        # Si no tiene rol o área, devolver todas las áreas
        return self.model.objects.all()


    def perform_create(self, serializer):
        """
        Asigna automáticamente el nombre del área según el rol del usuario.
        """
        user = self.request.user

        # Verificar si el usuario está autenticado
        if not user.is_authenticated:
            raise serializers.ValidationError("El usuario no está autenticado.")

        # Obtener el nombre del área según el rol
        area_nombre = user.get_area_nombre_by_role()

        # Si el rol no tiene área asignada, lanzar error
        if not area_nombre:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        # Validar si el área ya existe
        if Area.objects.filter(nombre=area_nombre).exists():
            raise serializers.ValidationError(f"El área '{area_nombre}' ya existe.")

        # Asignar el nombre automáticamente y guardar el área
        serializer.save(nombre=area_nombre)

    @action(detail=False, methods=['get'], url_path='simplificado')
    def simplificado(self, request):
        """
        Retorna una lista de áreas activas con solo id y nombre.
        """
        queryset = self.model.objects.filter(estado="Activa")
        serializer = AreaSimpleSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='mi-area')
    def mi_area(self, request):
        """
        Retorna el área asociada al usuario autenticado.
        Si no está autenticado, retorna un JSON con area = null.
        """
        user = request.user

        if not user.is_authenticated:
            return Response(
                {
                    "usuario": "anónimo",
                    "area": None,
                    "mensaje": "El usuario no está autenticado."
                },
                status=status.HTTP_200_OK
            )

        # Obtener nombre del área según el rol del usuario
        area_nombre = user.get_area_nombre_by_role()

        if not area_nombre:
            return Response(
                {
                    "usuario": user.username,
                    "area": None,
                    "mensaje": "El usuario no tiene un rol con área asignada."
                },
                status=status.HTTP_200_OK
            )

        area = Area.objects.filter(nombre=area_nombre).first()
        if not area:
            return Response(
                {
                    "usuario": user.username,
                    "area": None,
                    "mensaje": f"No se encontró el área '{area_nombre}'."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {
                "usuario": user.username,
                "area": {
                    "id": area.id,
                    "nombre": area.nombre
                }
            },
            status=status.HTTP_200_OK
        )


# Vista de la informacion de los miembros
class MemberViewSet(BaseViewSet):
    serializer_class = MemberSerializer
    model = Member

    def get_queryset(self):
        """
        Filtra los miembros para que el usuario solo vea los relacionados con su área asignada.
        """
        user = self.request.user

        if not user.is_authenticated:
            return self.model.objects.none()  # mejor no devolver todos si no está autenticado

        area_name = user.get_area_nombre_by_role()
        if area_name:
            return self.model.objects.filter(area__nombre=area_name)  # ahora área usa 'nombre'

        return self.model.objects.all()

    def perform_create(self, serializer):
        """
        Asigna automáticamente el área al miembro según el rol del usuario.
        """
        user = self.request.user

        if not user.is_authenticated:
            raise serializers.ValidationError("El usuario no está autenticado.")

        area_name = user.get_area_nombre_by_role()
        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        area = Area.objects.filter(nombre=area_name).first()
        if not area:
            raise serializers.ValidationError(f"El área '{area_name}' no existe.")

        # Validar que el nombre sea único dentro del área
        nombre = self.request.data.get('nombre')
        if Member.objects.filter(nombre=nombre, area=area).exists():
            raise ValidationError(f"Ya existe un miembro con el nombre '{nombre}' en el área '{area.nombre}'.")

        # Crear el miembro y asignar el área automáticamente
        member = serializer.save()
        member.area = area
        member.save()

    @action(detail=True, methods=["post"], url_path="asignar-area")
    def asignar_area(self, request, pk=None):
        """
        Asigna un área a un miembro (aunque ya tenga).
        Solo puede hacerlo un miembro con rol Presidente o Director.
        """
        # El miembro autenticado
        try:
            miembro_autenticado = Member.objects.get(user=request.user)
        except Member.DoesNotExist:
            return Response(
                {"detail": "El usuario autenticado no está vinculado a un miembro."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if miembro_autenticado.rol not in ["Presidente", "Director"]:
            return Response(
                {"detail": "No tienes permisos para asignar un área."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # El miembro al que se le asignará el área
        miembro_objetivo = get_object_or_404(Member, pk=pk)

        # Verificar que venga el id del área
        area_id = request.data.get("area_id")
        if not area_id:
            return Response(
                {"detail": "Debes enviar el campo area_id."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        area = get_object_or_404(Area, pk=area_id)

        # Asignación del área
        miembro_objetivo.area = area
        miembro_objetivo.save()

        return Response(
            {
                "detail": f"Área '{area.nombre}' asignada al miembro '{miembro_objetivo.nombre}'.",
                "miembro": MemberSerializer(miembro_objetivo).data,
            },
            status=status.HTTP_200_OK,
        )


class AreaDetailByNameView(APIView):
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'nombre',
                openapi.IN_QUERY,
                description="Nombre del área",
                type=openapi.TYPE_STRING,
                required=True
            )
        ],
        responses={200: "Detalle del área"}
    )
    def get(self, request, *args, **kwargs):
        nombre = request.query_params.get('nombre')
        if not nombre:
            return Response(
                {"error": "Parámetro 'nombre' requerido."},
                status=status.HTTP_400_BAD_REQUEST
            )
        # Buscar área con coincidencia exacta primero
        area = Area.objects.filter(nombre=nombre).first()
        
        # Si no se encuentra, buscar con coincidencia insensible a mayúsculas
        if not area:
            area = Area.objects.filter(nombre__iexact=nombre).first()
        
        # Si aún no se encuentra, buscar coincidencia parcial
        if not area:
            area = Area.objects.filter(nombre__icontains=nombre).first()
        
        if not area:
            return Response({"error": f"No se encontró el área '{nombre}'."}, status=status.HTTP_404_NOT_FOUND)

        serializer = AreaSerializer(area)
        return Response(serializer.data)