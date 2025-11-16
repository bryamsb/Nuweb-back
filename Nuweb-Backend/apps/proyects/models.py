from django.db import models
from django.core.exceptions import ValidationError
from apps.area.models import Area, Member
from apps.core.models.AuditableModel import AuditableModel


def _period_choices(start=2019, end=2026):
    # 2019–2026 con I / II (incluye 2025)
    return [(f"{y}-{t}", f"{y}-{t}") for y in range(start, end + 1) for t in ("I", "II")]


class Proyecto(AuditableModel):
    PERIOD_CHOICES = _period_choices(2019, 2026)
    
    nombre = models.CharField(max_length=150, unique=True)
    descripcion = models.TextField()
    fecha_inicio = models.DateField(null=True, blank=True)
    fecha_culminacion = models.DateField(null=True, blank=True)
    imagen = models.CharField(max_length=200, blank=True, null=True)
    periodo = models.CharField(max_length=30, blank=True, null=True, choices=PERIOD_CHOICES)
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name="proyectos")

    def save(self, *args, **kwargs):
        if self.fecha_culminacion and self.fecha_inicio and self.fecha_culminacion < self.fecha_inicio:
            raise ValidationError("La fecha de culminación no puede ser anterior a la fecha de inicio.")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre
    
    class Meta:
        db_table = "proyecto"
        verbose_name = "Proyecto"
        verbose_name_plural = "Proyectos"


class ParticipacionProyecto(models.Model):
    proyecto = models.ForeignKey(Proyecto, on_delete=models.CASCADE, related_name="participaciones")
    miembro = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="proyectos")
    responsabilidad = models.CharField(max_length=100)
    fecha_ingreso = models.DateField(null=True, blank=True)
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = "participacion_proyecto"
        verbose_name = "Participación en Proyecto"
        verbose_name_plural = "Participaciones en Proyectos"
        unique_together = ('proyecto', 'miembro')

    def __str__(self):
        return f"{self.miembro} en {self.proyecto} como {self.responsabilidad}"
