from rest_framework.routers import DefaultRouter
from apps.activity.api.views.actividades_viewsets import EventoViewSet

router = DefaultRouter()
router.register('eventos', EventoViewSet, basename='eventos')

urlpatterns = router.urls
