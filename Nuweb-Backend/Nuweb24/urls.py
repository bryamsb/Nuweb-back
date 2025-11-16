from django.contrib import admin
from django.urls import path, include
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.permissions import AllowAny
from rest_framework.routers import DefaultRouter

from apps.core.views.logout_view import LogoutAPIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.testimony.api.views.testimony_viewsets import TestimonioViewSet

schema_view = get_schema_view(
    openapi.Info(
        title="Documentacion API NuWeb",
        default_version='v0.1',
        description="NOTHING IMPORTANT",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="contact@snippets.local"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=[AllowAny],
)

router = DefaultRouter()
router.register(r'testimonios', TestimonioViewSet, basename='testimonios')

urlpatterns = [
    # Docs
    path('swagger.<str:format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    # Admin
    path('admin/', admin.site.urls),

    # APIs
    path('', include(router.urls)),               # << añade rutas del ViewSet
    path('area/', include('apps.area.api.routers')),
    path('activity/', include('apps.activity.api.routers')),
    path('proyects/', include('apps.proyects.api.routers')),
    path('users/', include('apps.users.api.routers')),

    # Auth
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
