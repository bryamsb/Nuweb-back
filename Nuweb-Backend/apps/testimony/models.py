from django.db import models
from django.conf import settings

from apps.area.models import Area
from apps.core.models.AuditableModel import AuditableModel


def _period_choices(start=2019, end=2030):
    return [
        (f"{y}-{t}", f"{y}-{t}")
        for y in range(start, end + 1)
        for t in ("I", "II")
    ]


class Testimony(AuditableModel):

    PERIOD_CHOICES = _period_choices(2019, 2030)

    DEGREE_CHOICES = [
        ("pregrado", "Pregrado"),
        ("egresado", "Egresado"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="testimonies"
    )

    name = models.CharField(max_length=100)

    last_name = models.CharField(max_length=100)

    testimony = models.TextField(blank=True, null=True)

    date = models.DateTimeField(auto_now_add=True)

    facebook = models.URLField(blank=True, null=True)

    linkedin = models.URLField(blank=True, null=True)

    other = models.URLField(blank=True, null=True)

    area = models.ForeignKey(
        Area,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="testimonies"
    )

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

    position = models.CharField(max_length=100, blank=True)

    user_creation_date = models.DateTimeField(null=True, blank=True)

    approved = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Testimony"
        verbose_name_plural = "Testimonies"

    def __str__(self):
        return f"{self.name} {self.last_name}"