from rest_framework import serializers
from apps.activity.models import Evento, EventInstance as Calendario
from apps.socialnetwork.models import RedSocial
from apps.area.models import Area
from datetime import datetime, date
from django.conf import settings
from django.utils import timezone


class RedSocialSerializer(serializers.ModelSerializer):
    class Meta:
        model = RedSocial
        fields = '__all__'


class CalendarioSerializer(serializers.ModelSerializer):
    duracion_horas = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Calendario
        fields = [
            'id', 'evento', 'fecha_inicio', 'fecha_fin',
            'ubicacion', 'es_virtual', 'link_reunion', 'created_date', 'duracion_horas'
        ]
        read_only_fields = ['created_date']

    def get_duracion_horas(self, obj):
        return obj.duracion


EventInstanceSerializer = CalendarioSerializer


class InstanceReadSerializer(serializers.ModelSerializer):
    date = serializers.SerializerMethodField()
    time = serializers.SerializerMethodField()
    location = serializers.CharField(source='ubicacion', default='')
    room_link = serializers.CharField(source='link_reunion', default='')
    registration_link = serializers.SerializerMethodField()
    title = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    targets = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()

    class Meta:
        model = Calendario
        fields = ['id', 'date', 'time', 'location', 'room_link',
                  'registration_link', 'title', 'description', 'targets', 'image']

    def get_date(self, obj):
        return obj.fecha_inicio.date().isoformat() if obj.fecha_inicio else ''

    def get_time(self, obj):
        if obj.fecha_inicio and obj.fecha_fin:
            return f"{obj.fecha_inicio.strftime('%H:%M')} - {obj.fecha_fin.strftime('%H:%M')}"
        return ''

    def get_registration_link(self, obj): return ''
    def get_title(self, obj): return ''
    def get_description(self, obj): return ''
    def get_targets(self, obj): return ''
    def get_image(self, obj): return ''


class ActivitySerializer(serializers.ModelSerializer):
    # Mapeo de campos frontend → modelo
    name = serializers.CharField(source='nombre')
    description = serializers.CharField(source='descripcion')
    start_date = serializers.DateField(source='fecha_inicio', required=False, allow_null=True)
    end_date = serializers.DateField(source='fecha_fin', required=False, allow_null=True)
    targets = serializers.CharField(source='objetivos', required=False, allow_null=True, allow_blank=True)
    registration_link = serializers.URLField(source='link_inscripcion', required=False, allow_null=True, allow_blank=True)
    image = serializers.URLField(source='imagen', required=False, allow_null=True, allow_blank=True)
    is_event = serializers.BooleanField(required=False, default=True)

    # Campos especiales manejados manualmente
    social_network = serializers.JSONField(required=False, allow_null=True, default=dict)
    area = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    instances = serializers.ListField(child=serializers.DictField(), required=False, default=list)
    room_link = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    schedule = serializers.ListField(child=serializers.DictField(), required=False, default=list)
    sponsors = serializers.CharField(required=False, allow_null=True, allow_blank=True)

    class Meta:
        model = Evento
        fields = [
            'id', 'name', 'description', 'start_date', 'end_date',
            'targets', 'registration_link', 'image', 'is_event',
            'social_network', 'area', 'instances', 'room_link', 'schedule', 'sponsors'
        ]

    def to_representation(self, instance):
        """Serialización de lectura: devuelve los datos formateados para el frontend."""
        ret = {}
        ret['id'] = instance.id
        ret['name'] = instance.nombre
        ret['description'] = instance.descripcion
        ret['start_date'] = instance.fecha_inicio.isoformat() if instance.fecha_inicio else None
        ret['end_date'] = instance.fecha_fin.isoformat() if instance.fecha_fin else None
        ret['targets'] = instance.objetivos or ''
        ret['registration_link'] = instance.link_inscripcion or ''
        ret['image'] = instance.imagen or ''
        ret['is_event'] = True
        ret['area'] = instance.area.name if instance.area else ''
        ret['room_link'] = ''
        ret['schedule'] = []
        ret['sponsors'] = []

        if instance.social_network:
            ret['social_network'] = {
                'facebook': instance.social_network.facebook or None,
                'linkedin': instance.social_network.linkedin or None,
                'other': instance.social_network.otro or None,
            }
        else:
            ret['social_network'] = {'facebook': None, 'linkedin': None, 'other': None}

        ret['instances'] = InstanceReadSerializer(
            instance.calendarios.all().order_by('fecha_inicio'), many=True
        ).data

        return ret

    def _resolve_area(self, area_str):
        if not area_str:
            return None
        try:
            return Area.objects.get(name=area_str)
        except Area.DoesNotExist:
            raise serializers.ValidationError({'area': f"El área '{area_str}' no existe."})

    def _create_or_update_social_network(self, social_data, existing=None):
        facebook = social_data.get('facebook') or None
        linkedin = social_data.get('linkedin') or None
        otro = social_data.get('other') or None
        if existing:
            existing.facebook = facebook
            existing.linkedin = linkedin
            existing.otro = otro
            existing.save()
            return existing
        return RedSocial.objects.create(facebook=facebook, linkedin=linkedin, otro=otro)

    def _make_aware(self, dt):
        if settings.USE_TZ and timezone.is_naive(dt):
            try:
                import pytz
                tz = pytz.timezone(settings.TIME_ZONE)
                return timezone.make_aware(dt, tz)
            except Exception:
                return timezone.make_aware(dt)
        return dt

    def _create_instances(self, evento, instances_data):
        for inst in instances_data:
            date_str = inst.get('date', '')
            time_str = inst.get('time', '')
            location = inst.get('location', '') or ''
            room_link = inst.get('room_link', '') or None
            es_virtual = bool(room_link)

            try:
                fecha = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else date.today()
            except ValueError:
                fecha = date.today()

            start_time, end_time = '00:00', '00:00'
            if time_str and ' - ' in time_str:
                parts = time_str.split(' - ')
                start_time = parts[0].strip()
                end_time = parts[1].strip()

            try:
                fi = self._make_aware(datetime.strptime(f"{fecha} {start_time}", '%Y-%m-%d %H:%M'))
                ff = self._make_aware(datetime.strptime(f"{fecha} {end_time}", '%Y-%m-%d %H:%M'))
            except ValueError:
                fi = self._make_aware(datetime.combine(fecha, datetime.min.time()))
                ff = fi

            Calendario.objects.create(
                evento=evento,
                fecha_inicio=fi,
                fecha_fin=ff,
                ubicacion=location,
                es_virtual=es_virtual,
                link_reunion=room_link,
            )

    def create(self, validated_data):
        social_data = validated_data.pop('social_network', None)
        area_str = validated_data.pop('area', None)
        instances_data = validated_data.pop('instances', [])
        validated_data.pop('room_link', None)
        validated_data.pop('schedule', None)
        validated_data.pop('sponsors', None)
        validated_data.pop('is_event', None)

        # El area viene del viewset (perform_create), pero si llega aquí la resolvemos
        if 'area' not in validated_data and area_str:
            validated_data['area'] = self._resolve_area(area_str)

        if social_data:
            validated_data['social_network'] = self._create_or_update_social_network(social_data)

        evento = Evento.objects.create(**validated_data)
        self._create_instances(evento, instances_data)
        return evento

    def update(self, instance, validated_data):
        social_data = validated_data.pop('social_network', None)
        area_str = validated_data.pop('area', None)
        instances_data = validated_data.pop('instances', None)
        validated_data.pop('room_link', None)
        validated_data.pop('schedule', None)
        validated_data.pop('sponsors', None)
        validated_data.pop('is_event', None)

        if social_data is not None:
            instance.social_network = self._create_or_update_social_network(
                social_data, instance.social_network
            )

        if area_str:
            area_obj = self._resolve_area(area_str)
            if area_obj:
                instance.area = area_obj

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if instances_data is not None:
            instance.calendarios.all().delete()
            self._create_instances(instance, instances_data)

        return instance


EventoSerializer = ActivitySerializer