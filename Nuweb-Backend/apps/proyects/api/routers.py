from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.proyects.api.views.proyects_viewsets import (
    ProyectoViewSet, ParticipacionProyectoViewSet,
    ProyectoDetailByNameView, ProyectoListByAreaView
)

router = DefaultRouter()
router.register(r'proyectos', ProyectoViewSet, basename='proyectos')
router.register(r'participaciones', ParticipacionProyectoViewSet, basename='participaciones')

# IMPORTANTE: Las rutas específicas deben ir ANTES del router para evitar conflictos
# Django intenta hacer match en orden, y si encuentra /proyectos/<pk>/ primero,
# tratará "by-area" o "by-name" como un PK
urlpatterns = [
    path('proyectos/by-name/', ProyectoDetailByNameView.as_view(), name='proyecto-by-name'),
    path('proyectos/by-area/', ProyectoListByAreaView.as_view(), name='proyecto-by-area'),
    path('', include(router.urls)),  # El router va al final
]
