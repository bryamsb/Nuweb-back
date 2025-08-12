from rest_framework.views import APIView
from apps.area.models import Area
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.area.api.serializers.areas_serializers import *
from apps.core.viewsets.core_viewsets import BaseViewSet
from rest_framework.permissions import AllowAny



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

        # Si el usuario no está autenticado, devolver todas las áreas
        if not user.is_authenticated:
            return self.model.objects.all()

        # Obtener el nombre del área asociada al rol del usuario
        area_name = user.get_area_name_by_role()

        # Aplicar filtro solo si el rol pertenece al mapeo
        if area_name:  # Ya se verifica en el método del modelo
            return self.model.objects.filter(name=area_name)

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
        area_name = user.get_area_name_by_role()

        # Si el rol no tiene área asignada, lanzar error
        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        # Validar si el área ya existe
        if Area.objects.filter(name=area_name).exists():
            raise serializers.ValidationError(f"El área '{area_name}' ya existe.")

        # Asignar el nombre automáticamente y guardar el área
        serializer.save(name=area_name)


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
            return self.model.objects.all()

        area_name = user.get_area_name_by_role()
        if area_name:
            return self.model.objects.filter(area__name=area_name)

        return self.model.objects.all()

    def perform_create(self, serializer):
        # Obtener el usuario actual
        user = self.request.user

        if not user.is_authenticated:
            raise serializers.ValidationError("El usuario no está autenticado.")

        area_name = user.get_area_name_by_role()
        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        area = Area.objects.filter(name=area_name).first()
        if not area:
            raise serializers.ValidationError(f"El área '{area_name}' no existe.")

        # Validar que el nombre y el apellido sean únicos
        name = self.request.data.get('name')
        last_name = self.request.data.get('last_name')

        if Member.objects.filter(name=name, last_name=last_name).exists():
            raise ValidationError(f"Ya existe un miembro con el nombre '{name}' y apellido '{last_name}'.")

        # Crear el miembro y asignar el área automáticamente
        member = serializer.save()
        member.area.add(area)




# Vista de la informacion de reuniones,integraciones y participaciones
class SynergyViewSet(BaseViewSet):
    

    def get_queryset(self):
        """
        Filtra las áreas para que el usuario solo vea las relacionadas con su rol.
        """
        user = self.request.user

        # Si el usuario no está autenticado, devolver todas las áreas
        if not user.is_authenticated:
            return self.model.objects.all()

        # Obtener el nombre del área asociada al rol del usuario
        area_name = user.get_area_name_by_role()

        # Aplicar filtro solo si el rol pertenece al mapeo
        if area_name:  # Ya se verifica en el método del modelo
            return self.model.objects.filter(area=area_name)

        # Si no tiene rol o área, devolver todas las áreas
        return self.model.objects.all()


    def perform_create(self, serializer):
        """
        Asigna automáticamente el área según el rol del usuario y valida que exista el área.
        """
        user = self.request.user

        # Verificar si el usuario está autenticado
        if not user.is_authenticated:
            raise serializers.ValidationError("El usuario no está autenticado.")

        # Obtener el nombre del área según el rol
        area_name = user.get_area_name_by_role()

        # Si el rol no tiene área asignada, lanzar error
        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        # Validar si el área existe
        area = Area.objects.filter(name=area_name).first()
        if not area:
            raise serializers.ValidationError(f"El área '{area_name}' no existe.")

        # Asignar el área a la sinergia y guardar
        serializer.save(area=area)

class AreaDetailByNameView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        
        name = request.GET.get('name')
        if not name:
            return Response({"error": "Parámetro 'name' requerido."}, status=status.HTTP_400_BAD_REQUEST)

        area = Area.objects.filter(name=name).first()
        if not area:
            return Response({"error": f"No se encontró el área '{name}'."}, status=status.HTTP_404_NOT_FOUND)

        serializer = AreaSerializer(area)
        return Response(serializer.data)
