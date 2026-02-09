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
        """
        Filtra los eventos según:
        - state=True
        - Query params:
            - ?nombre=...   -> busca nombre del evento (icontains)
            - ?area=...     -> filtra por area.name (icontains). Si no se pasa y user autenticado, usa user.get_area_name_by_role()
            - ?tipo=...     -> filtra por campo 'tipo' (exact)
            - ?fecha_inicio=YYYY-MM-DD &/| ?fecha_fin=YYYY-MM-DD
                -> filtra eventos que tengan al menos un calendario con fecha_inicio.date dentro del rango
        Todos los filtros se aplican de forma combinada (AND).
        """
        qs = self.model.objects.filter(state=True)
        params = self.request.query_params

        # 1) Nombre (icontains)
        nombre = params.get('nombre')
        if nombre:
            qs = qs.filter(nombre__icontains=nombre)

        # 2) Área (prioridad al query param 'area')
        area_param = params.get('area')
        if not area_param and self.request.user.is_authenticated:
            area_param = self.request.user.get_area_nombre_by_role()

        if area_param:
            qs = qs.filter(area__nombre__icontains=area_param)

        # 3) Tipo (exact match)
        tipo_param = params.get('tipo')
        if tipo_param:
            qs = qs.filter(tipo=tipo_param)

        # 4) Rango de fechas (solo fechas). Usamos calendarios__fecha_inicio__date
        fecha_inicio_param = params.get('fecha_inicio')
        fecha_fin_param = params.get('fecha_fin')

        if fecha_inicio_param or fecha_fin_param:
            # parsear y validar formato YYYY-MM-DD
            try:
                fecha_inicio = datetime.strptime(fecha_inicio_param, "%Y-%m-%d").date() if fecha_inicio_param else None
            except (ValueError, TypeError):
                return self.model.objects.none()
            try:
                fecha_fin = datetime.strptime(fecha_fin_param, "%Y-%m-%d").date() if fecha_fin_param else None
            except (ValueError, TypeError):
                return self.model.objects.none()

            if fecha_inicio and fecha_fin:
                if fecha_fin < fecha_inicio:
                    return self.model.objects.none()
                qs = qs.filter(
                    calendarios__fecha_inicio__date__gte=fecha_inicio,
                    calendarios__fecha_inicio__date__lte=fecha_fin
                )
            elif fecha_inicio:
                qs = qs.filter(calendarios__fecha_inicio__date__gte=fecha_inicio)
            elif fecha_fin:
                qs = qs.filter(calendarios__fecha_inicio__date__lte=fecha_fin)

        return qs.distinct()

    def perform_create(self, serializer):
        """
        Crea un nuevo evento asignando automáticamente el área del usuario.
        Si el usuario es admin y envía un área, usa esa área.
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

        # Determinar qué área usar
        area = None
        
        # Si el usuario es admin y envía un área, usar esa área
        if user.role == 'admin' and self.request.data.get('area'):
            area_id = self.request.data.get('area')
            try:
                # El área puede venir como ID (número) o como nombre (string)
                if isinstance(area_id, (int, str)) and str(area_id).isdigit():
                    # Es un ID numérico
                    area = Area.objects.get(id=int(area_id), estado='Activa')
                else:
                    # Es un nombre, buscar por nombre
                    area = Area.objects.get(nombre=area_id, estado='Activa')
            except (Area.DoesNotExist, ValueError, TypeError):
                raise ValidationError(f"El área con ID '{area_id}' no existe o no está activa.")
        else:
            # Para usuarios no-admin, usar el área del usuario
            area_nombre = user.get_area_nombre_by_role()
            if not area_nombre:
                raise ValidationError("El rol del usuario no tiene un área asignada.")
            
            try:
                area = Area.objects.get(nombre=area_nombre)
            except Area.DoesNotExist:
                raise ValidationError(f"El área '{area_nombre}' no existe.")

        # Guardar con el área asignada
        with transaction.atomic():
            serializer.save(area=area)

    @action(detail=False, methods=['get'])
    def por_area(self, request):
        """
        Endpoint para obtener eventos filtrados por área.
        Parámetro: ?area=NombreDelArea
        (Sigue disponible por compatibilidad)
        """
        area_nombre = request.query_params.get('area')
        if not area_nombre:
            return Response({"error": "Parámetro 'area' requerido"}, status=status.HTTP_400_BAD_REQUEST)

        eventos = self.model.objects.filter(
            area__nombre=area_nombre,
            state=True
        ).distinct()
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
