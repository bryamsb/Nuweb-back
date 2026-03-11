from django.contrib import admin
from django.urls import path, include
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.permissions import AllowAny
from rest_framework.routers import DefaultRouter

from apps.core.views.logout_view import LogoutAPIView
from apps.core.views.refresh_token_view import RefreshTokenAPIView
from apps.testimony.api.views.testimony_viewsets import TestimonyAPIView, TestimonioViewSet

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


# Swagger Documentation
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


# Router para ViewSets (compatibilidad con repo)
router = DefaultRouter()
router.register(r'testimonios', TestimonioViewSet, basename='testimonios')


urlpatterns = [

    # Swagger Docs
    path('swagger.<str:format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    # Admin
    path("admin/", admin.site.urls),

    # APIs
    path('', include(router.urls)),  # añadido del repo (ViewSets)

    path('contactanos/', include('apps.contactus.api.routers')),
    path('area/', include('apps.area.api.routers')),
    path('activity/', include('apps.activity.api.routers')),
    path('proyects/', include('apps.proyects.api.routers')),  # añadido del repo

    # Testimony API (tu lógica)
    path('testimony/', TestimonyAPIView.as_view(), name='buscar_testimonios'),
    path('testimony/<int:pk>/', TestimonyAPIView.as_view(), name='detalle_testimonio'),

    # Users
    path('users/', include('apps.users.api.routers')),

    # Auth
    path('logout/', LogoutAPIView.as_view(), name='logout'),

    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),

    # tu endpoint personalizado
    path('token_refresh/', RefreshTokenAPIView.as_view(), name='token_refresh'),

    # endpoint estándar JWT (repo)
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh_jwt'),

]