from rest_framework.routers import DefaultRouter
from apps.activity.api.views.actividades_viewsets import ActivityViewSet
from apps.activity.api.views.calendario_viewsets import CalendarioViewSet

router = DefaultRouter()
router.register('eventos', ActivityViewSet, basename='activity')
router.register('calendario', CalendarioViewSet, basename='calendario')

urlpatterns = router.urls
