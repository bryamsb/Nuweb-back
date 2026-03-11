from rest_framework import serializers
from apps.activity.models import Evento, EventInstance as Calendario
from apps.socialnetwork.models import RedSocial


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


class EventoSerializer(serializers.ModelSerializer):
    social_network = RedSocialSerializer(read_only=True)
    social_network_data = serializers.JSONField(write_only=True, required=False)
    calendarios = CalendarioSerializer(many=True, read_only=True)
    area_nombre = serializers.CharField(source='area.nombre', read_only=True)

    class Meta:
        model = Evento
        fields = [
            'id', 'nombre', 'tipo', 'descripcion', 'objetivos',
            'fecha_inicio', 'fecha_fin', 'link_inscripcion', 'imagen',
            'social_network', 'social_network_data', 'area', 'area_nombre',
            'estado', 'calendarios', 'created_date'
        ]
        extra_kwargs = {
            'area': {'required': False}
        }

    def create(self, validated_data):
        social_network_data = validated_data.pop('social_network_data', None)

        # Crear red social si se proporciona
        if social_network_data:
            social_network = RedSocial.objects.create(**social_network_data)
            validated_data['social_network'] = social_network

        return super().create(validated_data)

    def update(self, instance, validated_data):
        social_network_data = validated_data.pop('social_network_data', None)

        # Actualizar red social si se proporciona
        if social_network_data:
            if instance.social_network:
                for attr, value in social_network_data.items():
                    setattr(instance.social_network, attr, value)
                instance.social_network.save()
            else:
                social_network = RedSocial.objects.create(**social_network_data)
                instance.social_network = social_network

        return super().update(instance, validated_data)

    def to_representation(self, instance):
        data = super().to_representation(instance)

        return {
            'id': data.get('id'),
            'nombre': data.get('nombre'),
            'tipo': data.get('tipo'),
            'descripcion': data.get('descripcion'),
            'objetivos': data.get('objetivos'),
            'fecha_inicio': data.get('fecha_inicio'),
            'fecha_fin': data.get('fecha_fin'),
            'link_inscripcion': data.get('link_inscripcion'),
            'imagen': data.get('imagen'),
            'area': data.get('area_nombre'),
            'estado': data.get('estado'),
            'social_network': {
                'facebook': getattr(instance.social_network, 'facebook', '') or '',
                'linkedin': getattr(instance.social_network, 'linkedin', '') or '',
                'other': (
                    getattr(instance.social_network, 'other', '') or
                    getattr(instance.social_network, 'otro', '') or
                    ''
                ),
            } if instance.social_network else None,
            'calendarios': data.get('calendarios'),
            'created_date': data.get('created_date')
        }
