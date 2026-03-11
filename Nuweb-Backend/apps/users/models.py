from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models


class CustomUser(AbstractUser):

    ROLE_CHOICES = (
        ('admin', 'Admin'),  # añadido del repo
        ('otro', 'Otros'),
        ('proyectos', 'Proyectos'),
        ('academica', 'Academica'),
        ('marketing', 'Marketing'),
        ('gth', 'GTH'),
        ('relaciones-publicas', 'RRPP'),
        ('logistica-y-finanzas', 'LYF'),
    )

    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=50,
        choices=ROLE_CHOICES,
        blank=True,
        null=True
    )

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

    position = models.CharField(
        max_length=100,
        choices=[
            ('presidente', 'Presidente'),
            ('director', 'Director'),
            ('subdirector', 'Subdirector'),
            ('miembro', 'Miembro'),
            ('externo', 'Externo'),
        ],
        default='externo'
    )

    # mapping centralizado
    ROLE_AREA_MAPPING = {
        'otro': 'Otros',
        'proyectos': 'Proyectos',
        'academica': 'Academica',
        'marketing': 'Marketing',
        'gth': 'GTH',
        'relaciones-publicas': 'RRPP',
        'logistica-y-finanzas': 'LYF',
    }

    def get_area_name_by_role(self):
        """
        Retorna el nombre del área asociada al rol.
        """
        if not self.role:
            return None

        return self.ROLE_AREA_MAPPING.get(self.role.lower())

    # Alias para compatibilidad con el repo
    def get_area_nombre_by_role(self):
        """
        Alias para código del repo que usa español.
        """
        return self.get_area_name_by_role()