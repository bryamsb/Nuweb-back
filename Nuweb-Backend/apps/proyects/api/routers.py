from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.proyects.api.views.proyectos_viewsets import (
    ProyectoViewSet, ParticipacionProyectoViewSet,
    ProyectoDetailByNameView, ProyectoListByAreaView
)

router = DefaultRouter()
router.register(r'proyectos', ProyectoViewSet, basename='proyectos')
router.register(r'participaciones', ParticipacionProyectoViewSet, basename='participaciones')

urlpatterns = [
    path('', include(router.urls)),
    path('proyectos/by-name/', ProyectoDetailByNameView.as_view(), name='proyecto-by-name'),
    path('proyectos/by-area/', ProyectoListByAreaView.as_view(), name='proyecto-by-area'),
]
