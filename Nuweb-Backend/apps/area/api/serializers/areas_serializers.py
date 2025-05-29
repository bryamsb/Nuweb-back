from rest_framework import serializers

from apps.area.models import *
from apps.core.validators import validate_image_file


class SubAreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubArea
        fields = ['name_sub_area']

class AreaSerializer(serializers.ModelSerializer):
    # Incluir el campo 'sub_area_area' que puede ser una lista de subáreas, opcional
    sub_area_area = SubAreaSerializer(many=True, required=False)

    image = serializers.ImageField(validators=[validate_image_file])


    class Meta:
        model = Area
        exclude = ('created_date', 'modified_date', 'state')
        extra_kwargs = {
            'name': {'required': False}  # No es necesario que el cliente envíe el 'name'
        }

    def create(self, validated_data):
        # Extraemos los datos de las subáreas si están presentes
        sub_area_data = validated_data.pop('sub_area_area', [])

        # Crear el área
        area = Area.objects.create(**validated_data)

        # Crear las subáreas asociadas si se proporcionaron
        for sub_area in sub_area_data:
            SubArea.objects.create(area=area, **sub_area)

        return area

    def update(self, instance, validated_data):
        # Extraemos las subáreas del request
        sub_area_data = validated_data.pop('sub_area_area', [])

        # Actualizamos los campos del área
        instance.name = validated_data.get('name', instance.name)
        instance.image = validated_data.get('image', instance.image)
        instance.mission = validated_data.get('mission', instance.mission)
        instance.vision = validated_data.get('vision', instance.vision)
        instance.goal = validated_data.get('goal', instance.goal)
        instance.save()

        # Actualizamos las subáreas si se enviaron
        if sub_area_data:
            # Limpiar las subáreas actuales antes de agregar las nuevas
            instance.sub_area_area.all().delete()
            for sub_area in sub_area_data:
                SubArea.objects.create(area=instance, **sub_area)

        return instance


class MemberSerializer(serializers.ModelSerializer):
    # Campo anidado para las subáreas
    sub_area = SubAreaSerializer(many=True, required=False)

    photo = serializers.ImageField(validators=[validate_image_file])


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

        # Asociar subáreas
        for sub_area in sub_area_data:
            sub_area_instance, created = SubArea.objects.get_or_create(name_sub_area=sub_area['name_sub_area'], area=area)
            member.sub_area.add(sub_area_instance)

        return member

    def update(self, instance, validated_data):
        # Actualizar campos básicos del miembro
        instance.name = validated_data.get('name', instance.name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.position = validated_data.get('position', instance.position)
        instance.info = validated_data.get('info', instance.info)
        instance.photo = validated_data.get('photo', instance.photo)

        # Actualizar subáreas
        sub_area_data = validated_data.get('sub_area', [])
        if sub_area_data:
            instance.sub_area.clear()
            for sub_area in sub_area_data:
                sub_area_instance, created = SubArea.objects.get_or_create(name_sub_area=sub_area['name_sub_area'], area__in=instance.area.all())
                instance.sub_area.add(sub_area_instance)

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



class SynergySerializer(serializers.ModelSerializer):
    class Meta:
        model = Synergy
        exclude = ('created_date', 'modified_date', 'state')
        extra_kwargs = {
            'area': {'required': False}
        }

    def create(self, validated_data):
        return super().create(validated_data)