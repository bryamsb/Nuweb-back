from django.db import models

class RedSocial(models.Model):
    facebook = models.URLField(max_length=200, blank=True, null=True)
    linkedin = models.URLField(max_length=200, blank=True, null=True)
    otro = models.URLField(max_length=200, blank=True, null=True)

    class Meta:
        verbose_name = "Red social"
        verbose_name_plural = "Redes sociales"

    def __str__(self):
        return f"Red social {self.pk}"

    # (Opcional) Alias por si quieres exponer 'otro' también:
    @property
    def otro(self):
        return self.other
    @otro.setter
    def otro(self, value):
        self.other = value
