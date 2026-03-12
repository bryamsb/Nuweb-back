from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.core.exceptions import ValidationError


class CustomUser(AbstractUser):

    ROLE_CHOICES = (
        ('admin', 'Admin'),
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
        null=True,
        default='otro'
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

    ROLE_AREA_MAPPING = {
        'otro': 'Otros',
        'proyectos': 'Proyectos',
        'academica': 'Academica',
        'marketing': 'Marketing',
        'gth': 'GTH',
        'relaciones-publicas': 'RRPP',
        'logistica-y-finanzas': 'LYF',
    }

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def get_area_name_by_role(self):
        if not self.role:
            return None
        return self.ROLE_AREA_MAPPING.get(self.role.lower())

    def get_area_nombre_by_role(self):
        return self.get_area_name_by_role()

    def clean(self):

        valid_roles = [
            'admin', 'otro', 'proyectos', 'academica',
            'marketing', 'gth', 'relaciones-publicas', 'logistica-y-finanzas'
        ]

        valid_positions = [
            'presidente', 'director', 'subdirector', 'miembro', 'externo'
        ]

        if self.position and self.position not in valid_positions:
            raise ValidationError(
                f"Position inválido: '{self.position}'. Opciones válidas: {', '.join(valid_positions)}"
            )

        # 🔴 REGLA 1: presidente → role='otro' siempre
        if self.position == 'presidente':
            self.role = 'otro'

        # 🔴 REGLA 2: role='otro' (o sin role) solo permite position='presidente' o 'externo'
        # Cualquier otro position se fuerza a 'externo'
        effective_role = self.role or 'otro'
        if effective_role == 'otro' and self.position not in ('presidente', 'externo', None, ''):
            self.position = 'externo'

        if self.role and self.role not in valid_roles:
            raise ValidationError(
                f"Role inválido: '{self.role}'. Opciones válidas: {', '.join(valid_roles)}"
            )