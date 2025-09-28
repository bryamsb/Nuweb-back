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

    # Método para obtener todas las redes sociales disponibles
    def get_social_networks(self):
        networks = {}
        if self.facebook:
            networks['facebook'] = self.facebook
        if self.linkedin:
            networks['linkedin'] = self.linkedin
        if self.otro:
            networks['otro'] = self.otro
        return networks
