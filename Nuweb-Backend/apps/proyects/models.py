from django.db import models
from apps.area.models import Area
from apps.area.models import Area, Member  
from apps.core.models.AuditableModel import AuditableModel

class Proyecto(AuditableModel):
    ESTADO_CHOICES = [
        ('activo'),
        ('inactivo'),
        ('finalizado'),
    ]

    nombre = models.CharField(max_length=50)
    fecha_creacion = models.DateField()
    num_participantes = models.PositiveIntegerField()
    fecha_culminacion = models.DateField(blank=True, null=True)
    fecha_inicio = models.DateField()
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='activo'
    )
    imagen = models.ImageField(upload_to='proyectos/', blank=True, null=True)
    fecha_modificacion = models.DateField(auto_now=True)

    responsable = models.ForeignKey(
        Member,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='proyectos_responsables'
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='proyectos_area'
    )

    class Meta:
        verbose_name = 'proyect'

    def __str__(self):
        return self.nombre
