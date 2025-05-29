from rest_framework.routers import DefaultRouter

from apps.area.api.views.areas_viewsets import *

router = DefaultRouter()
router.register('main', AreaViewSet, basename='Area')
router.register('synergy', SynergyViewSet, basename='Synergy')
router.register('member', MemberViewSet, basename='Member')
router.register('inicio', SynergyViewSet, basename='Sinergy_area')

urlpatterns = router.urls
