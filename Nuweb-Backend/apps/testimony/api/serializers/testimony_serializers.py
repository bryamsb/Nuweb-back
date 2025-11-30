from rest_framework import serializers
from apps.testimony.models import Testimonio   

class TestimonioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Testimonio                      
        exclude = ('state', 'created_date', 'modified_date')
        extra_kwargs = {
            'nombre': {'required': True},
            'testimonio': {'required': True},
            'periodo': {'required': True},
            'grado': {'required': True},
            'foto': {'required': True},
            'area': {'required': True},
            'red_social': {'required': False}
        }

    def to_representation(self, instance):
        return {
            'id': instance.id,
            'nombre': instance.nombre,
            'testimonio': instance.testimonio,
            'periodo': instance.periodo,
            'grado': instance.grado,
            'foto': instance.foto,
            'area': instance.area.nombre if instance.area else None,
            'red_social': {
                'facebook': instance.red_social.facebook if instance.red_social and instance.red_social.facebook else '',
                'linkedin': instance.red_social.linkedin if instance.red_social and instance.red_social.linkedin else '',
                'otro': instance.red_social.otro if instance.red_social and instance.red_social.otro else '',
            } if instance.red_social else None,
        }