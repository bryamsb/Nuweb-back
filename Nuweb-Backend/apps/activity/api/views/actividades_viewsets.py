from django.db import transaction
from rest_framework.exceptions import ValidationError
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.viewsets.core_viewsets import BaseViewSet
from apps.activity.api.serializers.actividades_serializers import EventoSerializer
from apps.activity.models import Evento
from apps.area.models import Area


class EventoViewSet(BaseViewSet):
    serializer_class = EventoSerializer
    model = Evento

    def get_queryset(self):
        """
        Filtra los eventos según el área del usuario autenticado.
        """
        user = self.request.user

        if not user.is_authenticated:
            return self.model.objects.filter(state=True)

        # Obtener el área del usuario
        area_name = user.get_area_nombre_by_role()
        
        if area_name:
            return self.model.objects.filter(
                area__nombre=area_name, 
                state=True
            )

        return self.model.objects.filter(state=True)

    def perform_create(self, serializer):
        """
        Crea un nuevo evento asignando automáticamente el área del usuario.
        """
        # Validar nombre único
        nombre = self.request.data.get('nombre')
        if Evento.objects.filter(nombre=nombre, state=True).exists():
            raise ValidationError({
                "detail": f"Ya existe un evento con el nombre '{nombre}'."
            })

        # Validar usuario autenticado
        user = self.request.user
        if not user.is_authenticated:
            raise ValidationError("El usuario no está autenticado.")

        # Obtener área del usuario
        area_name = user.get_area_nombre_by_role()
        if not area_name:
            raise ValidationError("El rol del usuario no tiene un área asignada.")

        # Validar que el área existe
        try:
            area = Area.objects.get(nombre=area_name)
        except Area.DoesNotExist:
            raise ValidationError(f"El área '{area_name}' no existe.")

        # Guardar con el área asignada
        with transaction.atomic():
            serializer.save(area=area)

    @action(detail=False, methods=['get'])
    def por_area(self, request):
        """
        Endpoint para obtener eventos filtrados por área.
        """
        area_name = request.query_params.get('area')
        if not area_name:
            return Response({"error": "Parámetro 'area' requerido"}, status=400)
        
        eventos = self.model.objects.filter(
            area__nombre=area_name, 
            state=True
        )
        serializer = self.get_serializer(eventos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def activos(self, request):
        """
        Endpoint para obtener solo eventos activos.
        """
        eventos = self.model.objects.filter(
            estado=Evento.Estado.ACTIVA,
            state=True
        )
        serializer = self.get_serializer(eventos, many=True)
        return Response(serializer.data)