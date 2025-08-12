from rest_framework.routers import DefaultRouter
from django.urls import path

from apps.area.api.views.areas_viewsets import *

router = DefaultRouter()
router.register('main', AreaViewSet, basename='Area')
router.register('member', MemberViewSet, basename='Member')

# Rutas manuales
extra_urls = [
    path('detalle-area/', AreaDetailByNameView.as_view(), name='detalle-area'),
]

# Combina ambas
urlpatterns = router.urls + extra_urls