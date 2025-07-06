from rest_framework.routers import DefaultRouter

from apps.area.api.views.areas_viewsets import *

router = DefaultRouter()
router.register('main', AreaViewSet, basename='Area')
router.register('synergy', SynergyViewSet, basename='Synergy')
router.register('member', MemberViewSet, basename='Member')
router.register('inicio', SynergyViewSet, basename='Sinergy_area')
router.register('inicio-image', SynergyImageViewSet, basename='Sinergy_image')

urlpatterns = router.urls
