from django.db import models
from django.core.validators import URLValidator
from django.utils import timezone

from apps.area.models import Area
from apps.core.models.AuditableModel import AuditableModel


class Evento(AuditableModel):
    class Estado(models.TextChoices):
        ACTIVA = 'Activa', 'Activa'
        INACTIVA = 'Inactiva', 'Inactiva'

    class TipoEvento(models.TextChoices):
        CONFERENCIA = 'Conferencia', 'Conferencia'
        TALLER = 'Taller', 'Taller'
        SEMINARIO = 'Seminario', 'Seminario'
        WEBINAR = 'Webinar', 'Webinar'
        OTRO = 'Otro', 'Otro'

    # Campos principales
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    tipo = models.CharField(
        max_length=20,
        choices=TipoEvento.choices,
        default=TipoEvento.OTRO,
        verbose_name='Tipo de evento'
    )
    descripcion = models.TextField(verbose_name='Descripción')
    objetivos = models.TextField(verbose_name='Objetivos', blank=True, null=True)

    # Fechas resumen del evento (opcional): periodo global del evento
    fecha_inicio = models.DateField(blank=True, null=True, verbose_name='Fecha de inicio')
    fecha_fin = models.DateField(blank=True, null=True, verbose_name='Fecha de fin')

    # Enlaces y recursos (renombrado)
    link_inscripcion = models.URLField(
        blank=True,
        null=True,
        validators=[URLValidator()],
        verbose_name='Link de inscripción'
    )
    imagen = models.URLField(blank=True, null=True, verbose_name='Imagen')

    # Relaciones
    social_network = models.ForeignKey(
        "socialnetwork.RedSocial",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name='Red social'
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.CASCADE,
        related_name='eventos',
        verbose_name='Área'
    )

    # Estado y tipo
    estado = models.CharField(
        max_length=10,
        choices=Estado.choices,
        default=Estado.ACTIVA,
        verbose_name='Estado'
    )

    class Meta:
        verbose_name = 'Evento'
        verbose_name_plural = 'Eventos'
        ordering = ['-created_date']

    def __str__(self):
        return self.nombre

    @property
    def esta_activo(self):
        return self.estado == self.Estado.ACTIVA

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.fecha_fin and self.fecha_inicio and self.fecha_fin < self.fecha_inicio:
            raise ValidationError("La fecha de fin no puede ser anterior a la fecha de inicio")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Calendario(AuditableModel):
    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='calendarios',
        verbose_name='Evento'
    )
    fecha_inicio = models.DateTimeField(verbose_name='Fecha y hora de inicio')
    fecha_fin = models.DateTimeField(verbose_name='Fecha y hora de fin')
    ubicacion = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='Ubicación'
    )
    es_virtual = models.BooleanField(default=False, verbose_name='Es virtual')

    # Nuevo campo: link de reunión
    link_reunion = models.URLField(
        blank=True,
        null=True,
        validators=[URLValidator()],
        verbose_name='Link de reunión'
    )

    class Meta:
        verbose_name = 'Evento en calendario'
        verbose_name_plural = 'Eventos en calendario'
        ordering = ['fecha_inicio']

    def __str__(self):
        return f"{self.evento.nombre} - {self.fecha_inicio}"

    @property
    def duracion(self):
        """Calcula la duración del evento en horas"""
        if self.fecha_inicio and self.fecha_fin:
            diferencia = self.fecha_fin - self.fecha_inicio
            return diferencia.total_seconds() / 3600
        return 0

    @property
    def esta_proximo(self):
        """Verifica si el evento es en las próximas 48 horas"""
        if self.fecha_inicio:
            return (self.fecha_inicio - timezone.now()).total_seconds() <= 172800
        return False

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.fecha_fin and self.fecha_inicio and self.fecha_fin < self.fecha_inicio:
            raise ValidationError("La fecha/hora de fin no puede ser anterior a la fecha/hora de inicio")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
