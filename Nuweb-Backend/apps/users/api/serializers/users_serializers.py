from rest_framework import serializers
from apps.users.models import CustomUser  # Importa tu modelo CustomUser
from apps.area.models import Member, Area
from django.utils import timezone

# Serializador de registro de usuario
ROLE_AREA_MAPPING = {
    'proyectos': 'Proyectos',
    'academica': 'Academica',
    'marketing': 'Marketing',
    'gth': 'GTH',
    'relaciones-publicas': 'RRPP',
    'logistica-y-finanzas': 'LYF',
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

        # Validar que solo el admin pueda editar el rol
        if not (user and user.is_authenticated and user.role == 'admin'):
            raise serializers.ValidationError("No tienes permiso para modificar este campo.")

        return value

    def create(self, validated_data):
        """
        Crea un usuario con el rol predeterminado.
        """
        password = validated_data.pop('password', None)
        position = validated_data.pop('position', 'asesor')
        user = super().create(validated_data)
        if password:
            user.set_password(password)
            user.save()

        member = Member.objects.create(
            nombre=user.first_name,
            estado='Activa',
            informacion='',
            foto='',
            fecha_ingreso='',
            ciclo_relativo='',
            rol=position,  
        )

        # Asignar área según role
        area_name = ROLE_AREA_MAPPING.get(user.role)
        if area_name:
            area = Area.objects.filter(name=area_name).first()
            if area:
                member.area.add(area)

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


