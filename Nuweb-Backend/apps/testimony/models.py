from django.db import models
from apps.core.models.AuditableModel import AuditableModel


def _period_choices(start=2019, end=2026):
    # 2019–2026 con I / II (incluye 2025)
    return [(f"{y}-{t}", f"{y}-{t}") for y in range(start, end + 1) for t in ("I", "II")]


class Testimonio(AuditableModel):
    PERIOD_CHOICES = _period_choices(2019, 2026)
    DEGREE_CHOICES = [
        ("pregrado", "Pregrado"),
        ("egresado", "Egresado"),
    ]

    nombre = models.CharField(max_length=150)
    testimonio = models.TextField(blank=True, null=True)
    periodo = models.CharField(max_length=30, blank=True, null=True, choices=PERIOD_CHOICES)
    grado = models.CharField(max_length=30, blank=True, null=True, choices=DEGREE_CHOICES)
    foto = models.URLField(blank=True, null=True)

    area = models.ForeignKey(
        "area.Area",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="testimonios",
        db_column="area_id",
    )
    red_social = models.ForeignKey(
        "socialnetwork.RedSocial",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="testimonios",
        db_column="red_social_id",
    )

    class Meta:
        db_table = "testimonio"
        verbose_name = "Testimonio"
        verbose_name_plural = "Testimonios"

    def __str__(self):
        return self.nombre
