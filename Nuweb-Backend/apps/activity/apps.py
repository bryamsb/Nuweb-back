from django.apps import AppConfig
class ActivityConfig(AppConfig):  # Cambiar nombre
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.activity'
    verbose_name = 'Actividades y Eventos'