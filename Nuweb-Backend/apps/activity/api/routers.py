from rest_framework.routers import DefaultRouter
from apps.activity.api.views.actividades_viewsets import *

router = DefaultRouter()
router.register('eventos', ActivityViewSet, basename='actividad')

urlpatterns = router.urls
