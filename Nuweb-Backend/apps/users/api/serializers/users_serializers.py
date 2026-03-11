from rest_framework import serializers
from apps.users.models import CustomUser  # Importa tu modelo CustomUser
from apps.area.models import Member, Area
from django.utils import timezone

# Serializador de registro de usuario
ROLE_AREA_MAPPING = {
    'proyectos': 'Proyectos',
    'academica': 'Académica',
    'marketing': 'Marketing',
    'gth': 'GTH',
    'relaciones-publicas': 'RRPP',
    'logistica-y-finanzas': 'LyF',
}


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def validate_role(self, value):
        """
        Valida que el rol proporcionado sea válido y solo editable por el admin.
        """
        request = self.context.get('request')  # Obtener la solicitud
        user = request.user if request else None  # Obtener el usuario actual

        # Validar que el rol exista en las opciones permitidas
        valid_roles = dict(CustomUser.ROLE_CHOICES).keys()
        if value not in valid_roles:
            raise serializers.ValidationError(f"'{value}' no es un rol válido. Opciones: {list(valid_roles)}")

        # Validar que solo el admin pueda editar el rol (excepto al crear)
        if not (user and user.is_authenticated and user.role == 'admin'):
            # Solo bloquear si estamos en update, no en create
            if self.instance is not None:  # self.instance existe solo en update
                raise serializers.ValidationError("No tienes permiso para modificar este campo.")

        return value

    def create(self, validated_data):
        """
        Crea un usuario. Solo crea Member para miembros (admin y roles de área).
        Los externos no tienen Member asociado.
        """
        password = validated_data.pop('password', None)
        position = validated_data.pop('position', 'asesor')
        user = super().create(validated_data)
        if password:
            user.set_password(password)
            user.save()

        # Solo crear Member para miembros (admin y roles de área), no para externos
        if user.role != 'externo':
            area_name = ROLE_AREA_MAPPING.get(user.role)
            area = Area.objects.filter(nombre=area_name).first() if area_name else None
            Member.objects.create(
                nombre=user.first_name,
                estado='activo',
                informacion='',
                foto='',
                rol=position,
                area=area if area else Area.objects.first()
            )

        return user

    def update(self, instance, validated_data):
        """
        Actualiza los datos del usuario, manteniendo las restricciones en el campo `role`.
        """
        # Evitar cambios en el rol si no es admin
        if 'role' in validated_data:
            self.validate_role(validated_data['role'])

        password = validated_data.pop('password', None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

# Serializador de login
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


