from django.db import models
from django.db.models import Q, F
from apps.core.models.AuditableModel import AuditableModel


class Proyecto(AuditableModel):
    """
    Tabla: public.proyecto
    Campos del esquema: id, nombre, fecha_creacion(auto en AuditableModel),
    fecha_inicio, fecha_culminacion, descripcion, estado(AuditableModel), imagen, area_id
    """
    nombre = models.CharField(max_length=150)
    fecha_inicio = models.DateField(blank=True, null=True)
    fecha_culminacion = models.DateField(blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)
    imagen = models.URLField(blank=True, null=True)

    # Evitamos import circular usando referencia en string
    area = models.ForeignKey(
        'area.Area',
        on_delete=models.CASCADE,           # NOT NULL en DDL: si borras el área, se borran sus proyectos
        related_name='proyectos',
        db_column='area_id',
    )

    class Meta:
        db_table = 'proyecto'
        verbose_name = 'Proyecto'
        verbose_name_plural = 'Proyectos'
        constraints = [
            # Coherencia de fechas: fin >= inicio cuando ambas existen
            models.CheckConstraint(
                name='ck_proyecto_rango_fecha',
                check=Q(fecha_inicio__isnull=True) |
                      Q(fecha_culminacion__isnull=True) |
                      Q(fecha_culminacion__gte=F('fecha_inicio')),
            )
        ]

    def __str__(self):
        return self.nombre


class ParticipacionProyecto(models.Model):
    """
    Tabla: public.participacion_proyecto
    Campos: id, responsabilidad, estado, fecha_ingreso, proyecto_id, miembro_id
    UNIQUE(proyecto_id, miembro_id)
    """
    responsabilidad = models.CharField(max_length=100)
    estado = models.BooleanField(default=True)
    fecha_ingreso = models.DateField(blank=True, null=True)

    proyecto = models.ForeignKey(
        'proyects.Proyecto',
        on_delete=models.CASCADE,
        related_name='participaciones',
        db_column='proyecto_id',
    )
    miembro = models.ForeignKey(
        'area.Member',                       # si tu modelo se llama Miembro, usa 'area.Miembro'
        on_delete=models.CASCADE,
        related_name='proyectos_participados',
        db_column='miembro_id',
    )

    class Meta:
        db_table = 'participacion_proyecto'
        verbose_name = 'Participación en proyecto'
        verbose_name_plural = 'Participaciones en proyectos'
        constraints = [
            models.UniqueConstraint(
                fields=['proyecto', 'miembro'],
                name='uq_participacion_proyecto_miembro'
            )
        ]

    def __str__(self):
        return f'{self.miembro_id} en {self.proyecto_id} ({self.responsabilidad})'
