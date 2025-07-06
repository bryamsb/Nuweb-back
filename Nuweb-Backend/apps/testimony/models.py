from django.db import models

from apps.area.models import Area
from apps.core.models.AuditableModel import AuditableModel

class Testimony(AuditableModel):
    # Opciones para periodos
    PERIOD_CHOICES = [
        (f'{year}-{term}', f'{year}-{term}')
        for year in range(2019, 2024)
        for term in ['I', 'II']
    ]
    
    # Opciones para grados académicos
    DEGREE_CHOICES = [(grado, grado) for grado in [
        'pregrado', 'egresado',
    ]]

    # Campos del modelo
    
    name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    testimony = models.TextField(blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    other = models.URLField(blank=True, null=True)
    area = models.ForeignKey(Area, on_delete=models.CASCADE, blank=True, null=True)
    period = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        choices=PERIOD_CHOICES
    )
    degree = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        choices=DEGREE_CHOICES
    )

    class Meta:
        verbose_name = 'Testimony'
