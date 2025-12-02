from rest_framework.routers import DefaultRouter
from apps.activity.api.views.actividades_viewsets import EventoViewSet

router = DefaultRouter()
router.register('evento', EventoViewSet, basename='evento')

urlpatterns = router.urls
