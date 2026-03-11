from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models


class CustomUser(AbstractUser):
    # Definir los roles disponibles en el sistema
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('proyectos', 'Proyectos'),
        ('academica', 'Academica'),
        ('marketing', 'Marketing'),
        ('gth', 'GTH'),
        ('relaciones-publicas', 'Relaciones Públicas'),
        ('logistica-y-finanzas', 'Logistica y finanzas'),
        ('externo', 'Externo'),
    )

    role = models.CharField(
        max_length=50,
        choices=ROLE_CHOICES,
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
        'proyectos': 'Proyectos',
        'academica': 'Académica',
        'marketing': 'Marketing',
        'gth': 'GTH',
        'relaciones-publicas': 'RRPP',
        'logistica-y-finanzas': 'LyF',
    }

    def get_area_nombre_by_role(self):
        """
        Retorna el nombre del área asociada al rol.
        """
        if not self.role:
            return None
        return self.ROLE_AREA_MAPPING.get(self.role.lower())