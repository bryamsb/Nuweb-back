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

class AreaSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = ['id', 'nombre']  # solo estos campos


class MemberSerializer(serializers.ModelSerializer):

    class Meta:
        model = Member
        exclude = ('created_date', 'modified_date', 'state')
        extra_kwargs = {
            'area': {'required': False},  # Se asigna automáticamente
            'rol': {'required': True},    # Debe ser obligatorio
        }

    def create(self, validated_data):
        # Obtener el usuario actual
        user = self.context['request'].user

        # Obtener el área asignada al usuario
        area_nombre = user.get_area_nombre_by_role()
        if not area_nombre:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        # Validar si el área existe
        area = Area.objects.filter(name=area_nombre).first()
        if not area:
            raise serializers.ValidationError(f"El área '{area_nombre}' no existe.")

        # Crear el miembro y asignar el área automáticamente
        member = super().create(validated_data)
        member.area = area
        member.save()

        return member

    def update(self, instance, validated_data):
        instance.nombre = validated_data.get('nombre', instance.nombre)
        instance.estado = validated_data.get('estado', instance.estado)
        instance.informacion = validated_data.get('informacion', instance.informacion)
        instance.foto = validated_data.get('foto', instance.foto)
        instance.fecha_ingreso = validated_data.get('fecha_ingreso', instance.fecha_ingreso)
        instance.ciclo_relativo = validated_data.get('ciclo_relativo', instance.ciclo_relativo)
        instance.rol = validated_data.get('rol', instance.rol)
        instance.area = validated_data.get('area', instance.area)

        instance.save()
        return instance

    def to_representation(self, instance):
        return {
            'id': instance.id,
            'nombre': instance.nombre,
            'estado': instance.estado,
            'informacion': instance.informacion,
            'foto': instance.foto if instance.foto else '',
            'fecha_ingreso': instance.fecha_ingreso.strftime("%Y-%m-%d") if instance.fecha_ingreso else None,
            'ciclo_relativo': instance.ciclo_relativo,
            'rol': instance.rol.nombre if instance.rol else None,
            'area': instance.area.name if instance.area else None,
        }