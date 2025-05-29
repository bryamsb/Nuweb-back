from django.db import models

from apps.area.models import Area
from apps.core.models.AuditableModel import AuditableModel
from apps.socialnetwork.models import SocialNetwork


# Sponsors
class Sponsor(AuditableModel):
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='sponsor_images/', null=True, blank=True)

    def __str__(self):
        return self.name


class Activity(AuditableModel):
    name = models.CharField(max_length=100)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField()
    targets = models.TextField()
    registration_link = models.URLField(blank=True, null=True)
    sponsors = models.ManyToManyField('Sponsor', blank=True)
    social_network = models.ForeignKey(SocialNetwork, on_delete=models.CASCADE, blank=True, null=True)
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='activity_area')
    image = models.ImageField(upload_to='activity_images/', null=True, blank=True)
    is_event = models.BooleanField(default=True)

    def __str__(self):
        return self.name
