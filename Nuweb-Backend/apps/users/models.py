from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models


class CustomUser(AbstractUser):
    # Definir las posiciones disponibles en el sistema
    POSITION_CHOICES = (
        ('director', 'Director'),
        ('subdirector', 'Subdirector'),
        ('asesor', 'Asesor'),
        ('fantasmon', 'Fantasmon'),
    )

    role = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    role_position = models.CharField(
        max_length=50,
        choices=POSITION_CHOICES,
        blank=True,
        null=True
    )

    # Relación many-to-many con grupos y permisos
    groups = models.ManyToManyField(
        Group,
        related_name='customuser_set',
        blank=True,
    )

    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customuser_permissions',
        blank=True,
    )

    # Mapeo de roles a áreas centralizado
    ROLE_AREA_MAPPING = {
        'sistemas': 'Sistemas',
        'industrial': 'Industrial',
        'pmo': 'PMO',
        'investigacion': 'Investigación',
        'marketing': 'Marketing',
        'gth': 'GTH',
        'relaciones_publicas': 'Relaciones Públicas',
        'finanzas': 'Finanzas',
    }

    def get_area_name_by_role(self):
        """
        Retorna el nombre del área asociada al rol.
        """
        return self.ROLE_AREA_MAPPING.get(self.role)


    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"