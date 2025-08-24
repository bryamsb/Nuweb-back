from rest_framework import serializers
from apps.testimony.models import Testimonio   

class TestimonioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Testimonio                      
        exclude = ('state', 'created_date', 'modified_date')

    def to_representation(self, instance):
        return {
            'name': instance.name,
            'testimony': instance.testimony,
            'date': instance.date,
            'social_network': {
                'facebook': instance.facebook if instance.facebook else '',
                'linkedin': instance.linkedin if instance.linkedin else '',
                'other': instance.other if instance.other else '',
            },
            'area': instance.area.name if instance.area else None,
            'period': instance.period,
            'degree': instance.degree,
        }