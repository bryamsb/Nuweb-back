from django.db import models
from apps.core.models.AuditableModel import AuditableModel
from django.conf import settings


class Area(AuditableModel):

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    name = models.CharField(max_length=100, primary_key=True)

    image = models.URLField(null=True, blank=True)

    mission = models.TextField(null=True, blank=True)
    vision = models.TextField(null=True, blank=True)
    goal = models.TextField(null=True, blank=True)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active'
    )

    def save(self, *args, **kwargs):

        if self.pk:
            try:
                orig = Area.objects.get(pk=self.pk)

                if self.name != orig.name:
                    raise ValueError("No puedes modificar el área asignada.")

            except Area.DoesNotExist:
                pass

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Area'
        verbose_name_plural = 'Areas'


class Member(AuditableModel):

    POSITION_CHOICES = [
        ('president', 'President'),
        ('director', 'Director'),
        ('subdirector', 'Subdirector'),
        ('member', 'Member'),
        ('external', 'External'),
    ]

    position = models.CharField(
        max_length=100,
        choices=POSITION_CHOICES,
        default='external'
    )

    name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    info = models.CharField(max_length=100, blank=True)

    photo = models.URLField(null=True, blank=True)

    area = models.ForeignKey(
        'Area',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'
    )

    creation_date = models.DateTimeField(auto_now_add=True)

    user_creation_date = models.DateTimeField(null=True, blank=True)

    approved = models.BooleanField(default=False)

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='member',
        null=True,
        blank=True
    )

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {self.last_name}"

    class Meta:
        verbose_name = 'Member'
        verbose_name_plural = 'Members'