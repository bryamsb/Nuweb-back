from rest_framework.routers import DefaultRouter
from apps.proyects.api.views.proyects_viewsets import *

router = DefaultRouter()
router.register(r'proyectos', ProyectoViewSet, basename='proyectos')

urlpatterns = router.urls
