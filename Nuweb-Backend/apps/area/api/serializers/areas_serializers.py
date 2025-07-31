from rest_framework import serializers

from apps.area.models import *

class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = '__all__'
        extra_kwargs = {
            'nombre': {'required': True},
            'estado': {'default': 'Activa'},
            'imagen': {'required': False},
        }
        read_only_fields = ['fecha_creacion']


class MemberSerializer(serializers.ModelSerializer):

    class Meta:
        model = Member
        exclude = ('created_date', 'modified_date', 'state')
        extra_kwargs = {
            'area': {'required': False}  # No requerido porque se asignará automáticamente
        }

    def create(self, validated_data):
        # Obtener el usuario actual
        user = self.context['request'].user

        # Obtener el área asignada al usuario
        area_name = user.get_area_name_by_role()
        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        # Validar si el área existe
        area = Area.objects.filter(name=area_name).first()
        if not area:
            raise serializers.ValidationError(f"El área '{area_name}' no existe.")

        # Extraer datos de subárea
        sub_area_data = validated_data.pop('sub_area', [])

        # Crear el miembro y asignar el área automáticamente
        member = super().create(validated_data)
        member.area.add(area)

        return member

    def update(self, instance, validated_data):
        # Actualizar campos básicos del miembro
        instance.name = validated_data.get('name', instance.name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.position = validated_data.get('position', instance.position)
        instance.info = validated_data.get('info', instance.info)
        instance.photo = validated_data.get('photo', instance.photo)

        instance.save()
        return instance

    def to_representation(self, instance):
        return {
            'name': instance.name,
            'last_name': instance.last_name,
            'position': instance.position,
            'info': instance.info,
            'photo': instance.photo.url if instance.photo else '',
            'area': instance.area.first().name if instance.area.first() else '',
            'sub_area': [{'name_sub_area': sub_area.name_sub_area} for sub_area in instance.sub_area.all()]
        }
