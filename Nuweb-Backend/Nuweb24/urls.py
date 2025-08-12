from django.contrib import admin
from django.urls import path, include
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.permissions import AllowAny

from apps.core.views.logout_view import LogoutAPIView
from apps.core.views.refresh_token_view import RefreshTokenAPIView
from apps.testimony.api.views.testimony_viewsets import TestimonyAPIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


# Documentacion DRF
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

urlpatterns = [
    # Rutas para documentación Swagger y Redoc
    
    path('swagger.<str:format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),  # JSON schema
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),  # Swagger UI
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),  # ReDoc UI

    # Ruta para el admin
    path("admin/", admin.site.urls),

    # Inclusión de routers para diferentes aplicaciones
    path('contactanos/', include('apps.contactus.api.routers')),
    # path('contactanos/', ContactanosView.as_view(), name='contactanos_form'),
    path('testimony/', TestimonyAPIView.as_view(), name='buscar_testimonios'),
    path('area/', include('apps.area.api.routers')),
    path('activity/', include('apps.activity.api.routers')),

    # Rutas para el sistema de autenticación de usuarios
    path('users/', include('apps.users.api.routers')),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('token_refresh/', RefreshTokenAPIView.as_view(), name='token_refresh'),


    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),

    # Ya tienes esta, pero la dejo por claridad
    path('token_refresh/', TokenRefreshView.as_view(), name='token_refresh'),

]

