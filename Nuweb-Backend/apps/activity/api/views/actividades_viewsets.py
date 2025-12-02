from datetime import datetime
from django.db import transaction
from rest_framework.exceptions import ValidationError
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from apps.core.viewsets.core_viewsets import BaseViewSet
from apps.activity.api.serializers.actividades_serializers import EventoSerializer
from apps.activity.models import Evento
from apps.area.models import Area


class EventoViewSet(BaseViewSet):
    serializer_class = EventoSerializer
    model = Evento

    def get_queryset(self):
        qs = self.model.objects.filter(state=True)
        params = self.request.query_params

        # 1) Nombre
        nombre = params.get('nombre')
        if nombre:
            qs = qs.filter(nombre__icontains=nombre)

        # 2) Área
        area_param = params.get('area')
        if not area_param and self.request.user.is_authenticated:
            area_param = self.request.user.get_area_name_by_role()

        if area_param:
            qs = qs.filter(area__name__icontains=area_param)

        # 3) Tipo
        tipo_param = params.get('tipo')
        if tipo_param:
            qs = qs.filter(tipo=tipo_param)

        # 4) Rango de fechas (solapamiento real)
        fecha_inicio_param = params.get('fecha_inicio')
        fecha_fin_param = params.get('fecha_fin')

        if fecha_inicio_param or fecha_fin_param:
            try:
                fecha_inicio = datetime.strptime(fecha_inicio_param, "%Y-%m-%d").date() if fecha_inicio_param else None
                fecha_fin = datetime.strptime(fecha_fin_param, "%Y-%m-%d").date() if fecha_fin_param else None
            except (ValueError, TypeError):
                qs = qs.filter(pk__isnull=True)
                return qs

            if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
                qs = qs.filter(pk__isnull=True)
                return qs

            # Lógica de solapamiento correcta
            if fecha_inicio and fecha_fin:
                qs = qs.filter(
                    calendarios__fecha_inicio__date__lte=fecha_fin,
                    calendarios__fecha_fin__date__gte=fecha_inicio
                )
            elif fecha_inicio:
                qs = qs.filter(calendarios__fecha_fin__date__gte=fecha_inicio)
            elif fecha_fin:
                qs = qs.filter(calendarios__fecha_inicio__date__lte=fecha_fin)

        return qs.distinct()

    def perform_create(self, serializer):
        nombre = self.request.data.get('nombre')
        if Evento.objects.filter(nombre=nombre, state=True).exists():
            raise ValidationError({"detail": f"Ya existe un evento con el nombre '{nombre}'."})

        user = self.request.user
        if not user.is_authenticated:
            raise ValidationError("El usuario no está autenticado.")

        area_name = user.get_area_name_by_role()
        if not area_name:
            raise ValidationError("El rol del usuario no tiene un área asignada.")

        try:
            area = Area.objects.get(name=area_name)
        except Area.DoesNotExist:
            raise ValidationError(f"El área '{area_name}' no existe.")

        with transaction.atomic():
            serializer.save(area=area)

    @action(detail=False, methods=['get'])
    def por_area(self, request):
        area_name = request.query_params.get('area')
        if not area_name:
            return Response({"error": "Parámetro 'area' requerido"}, status=status.HTTP_400_BAD_REQUEST)

        eventos = self.model.objects.filter(area__name=area_name, state=True).distinct()
        serializer = self.get_serializer(eventos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def activos(self, request):
        eventos = self.model.objects.filter(estado=Evento.Estado.ACTIVA, state=True)
        serializer = self.get_serializer(eventos, many=True)
        return Response(serializer.data)
