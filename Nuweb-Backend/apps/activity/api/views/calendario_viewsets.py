from rest_framework.exceptions import ValidationError
from django.db import transaction

from apps.core.viewsets.core_viewsets import BaseViewSet
from apps.activity.api.serializers.actividades_serializers import CalendarioSerializer
from apps.activity.models import EventInstance as Calendario, Evento


class CalendarioViewSet(BaseViewSet):
    serializer_class = CalendarioSerializer
    model = Calendario

    def get_queryset(self):
        """
        Filtra los calendarios según:
        - state=True
        - Query params:
            - ?evento=<id>  -> filtra por ID del evento
        """
        qs = self.model.objects.filter(state=True)
        params = self.request.query_params

        # Filtrar por evento si se proporciona
        evento_id = params.get('evento')
        if evento_id:
            try:
                qs = qs.filter(evento_id=int(evento_id))
            except (ValueError, TypeError):
                return self.model.objects.none()

        return qs.order_by('fecha_inicio')

    def perform_create(self, serializer):
        """
        Crea un nuevo calendario validando que el evento existe y que el usuario tiene permisos.
        """
        # Validar usuario autenticado
        user = self.request.user
        if not user.is_authenticated:
            raise ValidationError("El usuario no está autenticado.")

        # Validar que el evento existe
        evento_id = self.request.data.get('evento')
        if not evento_id:
            raise ValidationError({"evento": "El campo 'evento' es requerido."})

        try:
            evento = Evento.objects.get(id=evento_id, state=True)
        except Evento.DoesNotExist:
            raise ValidationError({"evento": f"El evento con ID {evento_id} no existe."})

        # Validar que el usuario tiene permisos sobre el evento (mismo área)
        # Los admins pueden crear calendarios para cualquier evento
        if user.is_authenticated and user.role != 'admin':
            area_nombre = user.get_area_nombre_by_role()
            if area_nombre:
                # Comparación flexible que normaliza los nombres
                def normalize_area_name(name):
                    """Normaliza el nombre del área para comparación"""
                    if not name:
                        return ''
                    # Remover espacios, convertir a minúsculas, y manejar variaciones
                    normalized = name.replace(' ', '').replace('-', '').lower()
                    # Mapeo de variaciones
                    variations = {
                        'académica': 'academica',
                        'academica': 'academica',
                        'lyf': 'lyf',
                        'logisticayfinanzas': 'lyf',
                        'rrpp': 'rrpp',
                        'relacionespublicas': 'rrpp'
                    }
                    return variations.get(normalized, normalized)
                
                area_usuario_norm = normalize_area_name(area_nombre)
                area_evento_norm = normalize_area_name(evento.area.nombre)
                
                if area_usuario_norm != area_evento_norm:
                    raise ValidationError(
                        "No tienes permisos para crear calendarios para eventos de otras áreas."
                    )

        # Validar fechas
        fecha_inicio = serializer.validated_data.get('fecha_inicio')
        fecha_fin = serializer.validated_data.get('fecha_fin')

        if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
            raise ValidationError(
                {"fecha_fin": "La fecha de fin no puede ser anterior a la fecha de inicio."}
            )

        # Guardar el calendario
        with transaction.atomic():
            serializer.save(evento=evento)
