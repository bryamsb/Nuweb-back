from rest_framework import serializers
from apps.proyects.models import Proyecto, ParticipacionProyecto
from apps.area.models import Area, Member


class ProyectoSerializer(serializers.ModelSerializer):
    area = serializers.PrimaryKeyRelatedField(queryset=Area.objects.all(), required=False)

    class Meta:
        model = Proyecto
        exclude = ('state', 'created_date', 'modified_date')

    def to_representation(self, instance):
        return {
            "id": instance.id,
            "nombre": instance.nombre,
            "descripcion": instance.descripcion,
            "fecha_inicio": instance.fecha_inicio,
            "fecha_culminacion": instance.fecha_culminacion,
            "imagen": instance.imagen,
            "periodo": instance.periodo,
            "area": instance.area.name if instance.area else None,  # .name no .nombre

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
            "responsabilidad": instance.responsabilidad,
            "fecha_ingreso": instance.fecha_ingreso,
            "estado": instance.estado,
        }
