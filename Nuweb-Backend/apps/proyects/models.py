from django.db import models
from django.core.exceptions import ValidationError
from apps.area.models import Area, Member


class Proyecto(models.Model):
    ESTADOS = [
        ('Pendiente', 'Pendiente'),
        ('En progreso', 'En progreso'),
        ('Finalizado', 'Finalizado'),
    ]

    nombre = models.CharField(max_length=255, unique=True)
    descripcion = models.TextField()
    estado = models.CharField(max_length=20, choices=ESTADOS, default='Pendiente')
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name="proyectos")

    def save(self, *args, **kwargs):
        if self.fecha_fin < self.fecha_inicio:
            raise ValidationError("La fecha de fin no puede ser anterior a la fecha de inicio.")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class ParticipacionProyecto(models.Model):
    proyecto = models.ForeignKey(Proyecto, on_delete=models.CASCADE, related_name="participaciones")
    miembro = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="proyectos")
    rol = models.CharField(max_length=100)

    class Meta:
        unique_together = ('proyecto', 'miembro')

    def __str__(self):
        return f"{self.miembro} en {self.proyecto} como {self.rol}"
