from django.db import models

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
                if self.name != orig.name:
                    raise ValueError("No puedes modificar el área asignada.")
            except Area.DoesNotExist:
                pass  # El objeto aún no existe, no hace falta verificar en este caso

        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.name}'

    class Meta:
        verbose_name = 'Área'

class Member(models.Model):
    POSITION_CHOICES = [
        ('director', 'Director'),
        ('subdirector', 'Subdirector'),
        ('asesor', 'Asesor'),
        ('fantasmon', 'Fantasmon'),
    ]
    name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    position = models.CharField(max_length=100, choices=POSITION_CHOICES, default='director')
    info = models.CharField(max_length=100)
    area = models.ManyToManyField('Area')
    photo = models.URLField(null=True, blank=True)
    sub_area = models.ManyToManyField('SubArea', blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Member'
        verbose_name_plural = 'Member'

    def __str__(self):
        return self.name
