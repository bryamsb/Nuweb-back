from django.db import models

from apps.core.models.AuditableModel import AuditableModel


class Area(models.Model):
    ESTADO_CHOICES = [
        ('Activa', 'Activa'),
        ('Inactiva', 'Inactiva'),
    ]
    nombre = models.CharField(max_length=100, unique=True)
    objetivos = models.TextField()
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='Activa')
    fecha_creacion = models.DateField(auto_now_add=True)
    imagen = models.URLField(max_length=500, blank=True)

    def save(self, *args, **kwargs):
        # Solo verificar si es una actualización (cuando el objeto ya tiene pk)
        if self.pk:
            try:
                orig = Area.objects.get(pk=self.pk)
                if self.nombre != orig.nombre:
                    raise ValueError("No puedes modificar el área asignada.")
            except Area.DoesNotExist:
                pass  # El objeto aún no existe, no hace falta verificar en este caso

        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Área'


class Member(AuditableModel):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150)

    estado = models.CharField(
        max_length=50,
        choices=[
            ('activo', 'Activo'),
            ('inactivo', 'Inactivo'),
            ('suspendido', 'Suspendido'),
        ],
        default='activo'
    )

    rol = models.CharField(
        max_length=50,
        choices=[
            ('presidente', 'Presidente'),
            ('director', 'Director'),
            ('miembro', 'Miembro'),
        ],
        default='miembro'
    )

    informacion = models.TextField(null=True, blank=True)
    foto = models.URLField(null=True, blank=True)
    fecha_ingreso = models.DateField(auto_now_add=True)  # se guarda automáticamente la fecha de creación
    ciclo_relativo = models.IntegerField(null=True, blank=True)

    # Relaciones
    area = models.ForeignKey(
        'Area',
        on_delete=models.CASCADE,
        related_name='miembros'
    )

    class Meta:
        verbose_name = 'Miembro'
        verbose_name_plural = 'Miembros'

    def __str__(self):
        return f"{self.nombre} ({self.rol})"
