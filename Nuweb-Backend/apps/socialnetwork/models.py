from django.db import models


# Create your models here.
class SocialNetwork(models.Model):
    facebook = models.URLField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    other = models.URLField(blank=True, null=True)

    class Meta:
        verbose_name_plural = 'Social Network'


    def __str__(self):
        return f"Social Network {self.id}"