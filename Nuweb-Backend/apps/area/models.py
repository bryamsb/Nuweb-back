from django.db import models

from apps.core.models.AuditableModel import AuditableModel
from apps.socialnetwork.models import SocialNetwork


class Area(AuditableModel):
    name = models.CharField(max_length=100, primary_key=True)
    image = models.ImageField(upload_to='area_images/', null=True, blank=True)
    mission = models.TextField(null=True, blank=True)
    vision = models.TextField(null=True, blank=True)
    goal = models.TextField(null=True, blank=True)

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


class SubArea(AuditableModel):
    name_sub_area = models.CharField(max_length=100)
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='sub_area_area')


class Synergy(AuditableModel):
    meeting = models.CharField(max_length=100)
    integration = models.CharField(max_length=100)
    participation = models.CharField(max_length=100)
    it_has_been_made = models.DateField()
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='sinergia_area')

    class Meta:
        verbose_name = 'Synergy'


class SynergyImage(AuditableModel):
    metting_image = models.ImageField(upload_to='synergy_images/', null=True, blank=True)
    integration_image = models.ImageField(upload_to='synergy_images/', null=True, blank=True)
    participation_image = models.ImageField(upload_to='synergy_images/', null=True, blank=True)
    synergy = models.ForeignKey(Synergy, on_delete=models.CASCADE)


class Member(AuditableModel):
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
    photo = models.ImageField(upload_to='member_images/', null=True, blank=True)
    sub_area = models.ManyToManyField('SubArea', blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Member'
        verbose_name_plural = 'Member'

    def __str__(self):
        return self.name
