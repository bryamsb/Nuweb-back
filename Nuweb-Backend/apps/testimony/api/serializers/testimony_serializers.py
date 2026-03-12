from rest_framework import serializers

from apps.testimony.models import Testimony
from apps.area.models import Area


AREA_MAP = {
    'proyectos': 'Proyectos',
    'academica': 'Academica',
    'gth': 'GTH',
    'relaciones-publicas': 'RRPP',
    'marketing': 'Marketing',
    'logistica-y-finanzas': 'LYF',
    'otro': 'Otros'
}


class TestimonySerializer(serializers.ModelSerializer):

    name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)

    user = serializers.PrimaryKeyRelatedField(read_only=True)

    area = serializers.SlugRelatedField(
        queryset=Area.objects.all(),
        slug_field='name',
        allow_null=True,
        required=False
    )

    position = serializers.CharField(read_only=True)

    class Meta:
        model = Testimony
        exclude = ('state', 'created_date', 'modified_date')

        # Mejora tomada del repo
        extra_kwargs = {
            'testimony': {'required': True},
            'period': {'required': False},
            'degree': {'required': False},
        }

    def create(self, validated_data):

        request = self.context.get('request')

        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("Debes estar autenticado.")

        user = request.user
        member = getattr(user, 'member', None)

        # rol del usuario
        user_role = getattr(user, 'role', None)

        area_name = AREA_MAP.get(user_role)

        area_obj = Area.objects.filter(name=area_name).first() if area_name else None

        # datos del member
        position = member.position if member else 'externo'
        user_creation_date = member.creation_date if member else None

        # aprobación automática
        approved_positions = ['presidente', 'director', 'subdirector']

        approved = position in approved_positions

        testimony = Testimony.objects.create(
            user=user,
            name=user.first_name,
            last_name=user.last_name,
            area=area_obj,
            position=position,
            user_creation_date=user_creation_date,
            approved=approved,
            **validated_data
        )

        return testimony

    def to_representation(self, instance):

        return {
            'id': instance.id,

            'name': instance.name,
            'last_name': instance.last_name,

            'testimony': instance.testimony,

            'date': instance.date,
            'user_creation_date': instance.user_creation_date,

            'approved': instance.approved,

            'social_network': {
                'facebook': instance.facebook or '',
                'linkedin': instance.linkedin or '',
                'other': instance.other or '',
            },

            'area': instance.area.name if instance.area else None,

            'period': instance.period,

            'degree': instance.degree,

            'position': instance.position,
        }