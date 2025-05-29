from rest_framework import serializers

from apps.activity.models import *
from apps.core.validators import validate_image_file


class SponsorSerializer(serializers.Serializer):
    name = serializers.CharField()
    logo = serializers.ImageField(validators=[validate_image_file])

class ActivitySerializer(serializers.ModelSerializer):
    social_network = serializers.JSONField(write_only=True, required=False)
    sponsors = SponsorSerializer(many=True, required=False)

    image = serializers.ImageField(validators=[validate_image_file])


    class Meta:
        model = Activity
        exclude = ('created_date', 'modified_date', 'state')
        extra_kwargs = {
            'area': {'required': False}
        }

    def create(self, validated_data):
        social_network_data = validated_data.pop('social_network', None)
        sponsors_data = validated_data.pop('sponsors', [])

        social_network = None
        if social_network_data:
            if isinstance(social_network_data, dict):
                social_network = SocialNetwork.objects.create(**social_network_data)
            elif isinstance(social_network_data, SocialNetwork):
                social_network = social_network_data
            else:
                raise ValueError("Los datos de social_network deben ser un diccionario o una instancia de SocialNetwork.")

        activity = Activity.objects.create(**validated_data, social_network=social_network)

        if sponsors_data:
            for sponsor_data in sponsors_data:
                Sponsor.objects.create(**sponsor_data)
            sponsors = Sponsor.objects.filter(name__in=[sponsor['name'] for sponsor in sponsors_data])
            activity.sponsors.set(sponsors)

        return activity

    def to_representation(self, instance):
        return {
            'start_date': instance.start_date,
            'end_date': instance.end_date,
            'name': instance.name,
            'description': instance.description,
            'targets': instance.targets,
            'registration_link': instance.registration_link,
            'sponsors': [{'name': sponsor.name, 'logo': sponsor.logo} for sponsor in instance.sponsors.all()],
            'social_network': {
                'facebook': instance.social_network.facebook if instance.social_network else '',
                'linkedin': instance.social_network.linkedin if instance.social_network else '',
                'other': instance.social_network.other if instance.social_network else '',
            },
            'area': instance.area.name,
            'image': instance.image,
            'is_event': instance.is_event,
        }

    def update(self, instance, validated_data):
        # Actualizar campos principales
        instance.name = validated_data.get('name', instance.name)
        instance.start_date = validated_data.get('start_date', instance.start_date)
        instance.end_date = validated_data.get('end_date', instance.end_date)
        instance.description = validated_data.get('description', instance.description)

        # Actualizar SocialNetwork
        social_network_data = validated_data.get('social_network', {})
        if social_network_data:
            social_network = instance.social_network
            for attr, value in social_network_data.items():
                setattr(social_network, attr, value)
            social_network.save()

        # Actualizar patrocinadores
        sponsors_data = validated_data.get('sponsors', [])
        if sponsors_data:
            for sponsor_data in sponsors_data:
                sponsor_instance = Sponsor.objects.filter(name=sponsor_data['name']).first()
                if sponsor_instance:
                    # Actualizar patrocinador existente
                    sponsor_instance.logo = sponsor_data.get('logo', sponsor_instance.logo)
                    sponsor_instance.save()
                else:
                    # Crear nuevo patrocinador si no existe
                    sponsor_instance = Sponsor.objects.create(**sponsor_data)
                instance.sponsors.add(sponsor_instance)

        instance.save()
        return instance