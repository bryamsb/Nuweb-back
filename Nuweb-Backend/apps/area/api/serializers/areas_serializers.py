from rest_framework import serializers
from apps.area.models import *


class AreaSerializer(serializers.ModelSerializer):

    class Meta:
        model = Area
        fields = '__all__'
        extra_kwargs = {
            'name': {'required': True},
            'status': {'default': 'Active'},
            'image': {'required': False},
        }
        read_only_fields = ['created_date']


# -----------------------------
# EXTRA DEL REPO (SE MANTIENE)
# -----------------------------
class AreaSimpleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Area
        fields = ['id', 'name']


class MemberSerializer(serializers.ModelSerializer):

    class Meta:
        model = Member
        exclude = ('created_date', 'modified_date', 'state')

        extra_kwargs = {
            'area': {'required': False},  # se asigna automáticamente
            'role': {'required': True},   # útil del repo
        }

    def create(self, validated_data):

        user = self.context['request'].user

        area_name = user.get_area_name_by_role()

        if not area_name:
            raise serializers.ValidationError(
                "El rol del usuario no tiene un área asignada."
            )

        area = Area.objects.filter(name=area_name).first()

        if not area:
            raise serializers.ValidationError(
                f"El área '{area_name}' no existe."
            )

        member = super().create(validated_data)

        # tu lógica ManyToMany
        member.area.add(area)

        return member

    def update(self, instance, validated_data):

        instance.name = validated_data.get('name', instance.name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.position = validated_data.get('position', instance.position)
        instance.info = validated_data.get('info', instance.info)
        instance.photo = validated_data.get('photo', instance.photo)

        instance.save()

        return instance

    def to_representation(self, instance):

        area = instance.area.first()

        return {
            'id': instance.id,
            'name': instance.name,
            'last_name': instance.last_name,
            'position': instance.position,
            'info': instance.info,
            'photo': instance.photo.url if instance.photo else '',
            'area': area.name if area else '',
            'role': instance.role.name if instance.role else None
        }