from rest_framework.routers import DefaultRouter
from apps.activity.api.views.actividades_viewsets import EventoViewSet
from apps.activity.api.views.calendario_viewsets import CalendarioViewSet

router = DefaultRouter()
router.register('evento', EventoViewSet, basename='evento')
router.register('calendario', CalendarioViewSet, basename='calendario')

urlpatterns = router.urls
