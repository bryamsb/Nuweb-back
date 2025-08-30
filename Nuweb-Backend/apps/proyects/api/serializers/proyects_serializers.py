from rest_framework import serializers
from apps.proyects.models import Proyecto, ParticipacionProyecto
from apps.area.models import Area, Member


class ProyectoSerializer(serializers.ModelSerializer):
    area = serializers.PrimaryKeyRelatedField(queryset=Area.objects.all())

    class Meta:
        model = Proyecto
        fields = '__all__'

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

    def to_representation(self, instance):
        return {
            "id": instance.id,
            "nombre": instance.nombre,
            "descripcion": instance.descripcion,
            "estado": instance.estado,
            "fecha_inicio": instance.fecha_inicio,
            "fecha_fin": instance.fecha_fin,
            "area": instance.area.nombre if instance.area else None,
        }


class ParticipacionProyectoSerializer(serializers.ModelSerializer):
    proyecto = serializers.PrimaryKeyRelatedField(queryset=Proyecto.objects.all())
    miembro = serializers.PrimaryKeyRelatedField(queryset=Member.objects.all())

    class Meta:
        model = ParticipacionProyecto
        fields = '__all__'

    def to_representation(self, instance):
        return {
            "id": instance.id,
            "proyecto": instance.proyecto.nombre,
            "miembro": str(instance.miembro),
            "rol": instance.rol,
        }
