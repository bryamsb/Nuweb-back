from rest_framework import serializers
from apps.users.models import CustomUser
from apps.area.models import Member, Area


ROLE_AREA_MAPPING = {
    'proyectos': 'Proyectos',
    'academica': 'Academica',
    'marketing': 'Marketing',
    'gth': 'GTH',
    'relaciones-publicas': 'RRPP',
    'logistica-y-finanzas': 'LYF',
}


class UserSerializer(serializers.ModelSerializer):

    position = serializers.CharField(required=False, default='externo')

    class Meta:
        model = CustomUser
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'password',
            'position'
        ]
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate_role(self, value):

        request = self.context.get('request')
        user = request.user if request else None

        valid_roles = dict(CustomUser.ROLE_CHOICES).keys()

        if value not in valid_roles:
            raise serializers.ValidationError(
                f"'{value}' no es un rol válido. Opciones: {list(valid_roles)}"
            )

        # mejora del repo: solo bloquear en UPDATE
        if self.instance is not None:
            if not (user and user.is_authenticated and user.role == 'admin'):
                raise serializers.ValidationError(
                    "No tienes permiso para modificar este campo."
                )

        return value


    def create(self, validated_data):

        password = validated_data.pop('password', None)
        position = validated_data.pop('position', 'externo')

        user = super().create(validated_data)

        if password:
            user.set_password(password)
            user.save()

        # Crear miembro asociado
        member = Member.objects.create(
            nombre=user.first_name,
            estado='Activa',
            informacion='',
            foto='',
            rol=position
        )

        # Asignar área según role
        area_name = ROLE_AREA_MAPPING.get(user.role)

        if area_name:
            area = Area.objects.filter(name=area_name).first()

            if area:
                member.area.add(area)

        return user


    def update(self, instance, validated_data):

        if 'role' in validated_data:
            self.validate_role(validated_data['role'])

        password = validated_data.pop('password', None)

        user = super().update(instance, validated_data)

        if password:
            user.set_password(password)
            user.save()

        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()