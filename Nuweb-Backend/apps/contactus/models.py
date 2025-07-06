from django.db import models

from apps.core.models.AuditableModel import AuditableModel


class ContactUs(AuditableModel):
    id_contact = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.CharField('Correo*', max_length=100)
    telephone = models.CharField(max_length=12, null=True, blank=True)
    message = models.TextField('Mensaje*')

    class Meta:
        verbose_name = 'ContactUs'
        verbose_name_plural = 'ContactUs'

    def __str__(self):
        return self.name
