from rest_framework.routers import DefaultRouter

from apps.contactus.api.views.contacto_viewsets import *

router = DefaultRouter()
router.register('main', ContactUsViewSet, basename='main')
urlpatterns = router.urls
