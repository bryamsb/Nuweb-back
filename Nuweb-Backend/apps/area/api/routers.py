from rest_framework.routers import DefaultRouter
from apps.area.api.views.areas_viewsets import *

router = DefaultRouter()
router.register('area', AreaViewSet, basename='Area')
router.register('member', MemberViewSet, basename='Member')

urlpatterns = router.urls