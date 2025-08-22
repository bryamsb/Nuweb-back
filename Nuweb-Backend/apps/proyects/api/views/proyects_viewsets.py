from rest_framework import status
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from apps.proyects.api.serializers.proyects_serializers import ProyectoSerializer
from apps.proyects.models import Proyecto
from apps.core.viewsets.core_viewsets import BaseViewSet


class ProyectoViewSet(BaseViewSet):
    serializer_class = ProyectoSerializer
    model = Proyecto

    def destroy(self, request, *args, **kwargs):
        return Response(
            {'detail': 'No tienes permiso para eliminar un proyecto.'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.model.objects.all()

        area_nombre = user.get_area_nombre_by_role()
        if area_nombre:
            return self.model.objects.filter(area__nombre=area_nombre)

        return self.model.objects.all()

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise ValidationError("El usuario no está autenticado.")

        area_nombre = user.get_area_nombre_by_role()
        if not area_nombre:
            raise ValidationError("El rol del usuario no tiene un área asignada.")

        serializer.save(area=user.area_set.first())
