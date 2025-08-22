from rest_framework import serializers
from apps.proyects.models import Proyecto
from apps.area.models import Area, Member


class ProyectoSerializer(serializers.ModelSerializer):
    area = serializers.SlugRelatedField(
        slug_field='nombre',
        queryset=Area.objects.all(),
        required=False,
        allow_null=True
    )
    responsable = serializers.SlugRelatedField(
        slug_field='name',
        queryset=Member.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Proyecto
        fields = '__all__'
        read_only_fields = ['fecha_creacion', 'fecha_modificacion']

    def create(self, validated_data):
        """
        Permite asignar automáticamente un área o responsable según el usuario,
        si fuese necesario (similar a como hicimos en Member).
        """
        return super().create(validated_data)

    def update(self, instance, validated_data):
        """
        Actualización segura de Proyecto
        """
        instance.nombre = validated_data.get('nombre', instance.nombre)
        instance.objetivos = validated_data.get('objetivos', instance.objetivos)
        instance.estado = validated_data.get('estado', instance.estado)
        instance.num_participantes = validated_data.get('num_participantes', instance.num_participantes)
        instance.fecha_inicio = validated_data.get('fecha_inicio', instance.fecha_inicio)
        instance.fecha_culminacion = validated_data.get('fecha_culminacion', instance.fecha_culminacion)
        instance.imagen = validated_data.get('imagen', instance.imagen)
        instance.area = validated_data.get('area', instance.area)
        instance.responsable = validated_data.get('responsable', instance.responsable)

        instance.save()
        return instance

    def to_representation(self, instance):
        """
        Personaliza la salida de Proyecto
        """
        return {
            'id': instance.id,
            'nombre': instance.nombre,
            'objetivos': instance.objetivos,
            'estado': instance.estado,
            'num_participantes': instance.num_participantes,
            'fecha_inicio': instance.fecha_inicio,
            'fecha_culminacion': instance.fecha_culminacion,
            'fecha_creacion': instance.fecha_creacion,
            'fecha_modificacion': instance.fecha_modificacion,
            'imagen': instance.imagen.url if instance.imagen else '',
            'area': instance.area.nombre if instance.area else None,
            'responsable': instance.responsable.name if instance.responsable else None,
        }
