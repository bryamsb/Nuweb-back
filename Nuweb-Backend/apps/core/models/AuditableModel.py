from django.db import models


# Create your models here.
class AuditableModel(models.Model):
    state = models.BooleanField('Estado', default=True)
    created_date = models.DateTimeField('Fecha de cración', auto_now_add=True, null=True, blank=True)
    modified_date = models.DateTimeField('Fecha de modificacion', auto_now=True, null=True, blank=True)

    # deleted_date = models.DateTimeField('Fecha de eliminacion', null=True, blank=True, auto_now=True)

    class Meta:
        abstract = True