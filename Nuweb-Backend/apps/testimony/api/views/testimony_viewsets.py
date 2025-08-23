# apps/testimony/api/views/testimony_viewsets.py
from rest_framework import viewsets, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.testimony.models import Testimonio
from apps.testimony.api.serializers.testimony_serializers import TestimonioSerializer


class TestimonioViewSet(viewsets.ModelViewSet):
    """
    ViewSet con el mismo comportamiento que tu APIView anterior,
    pero compatible con el router de DRF configurado en urls.py.
    """
    serializer_class = TestimonioSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Testimonio.objects.filter(state=True)

        # Filtros (acepta nombres nuevos y antiguos)
        area_id = self.request.query_params.get('area') or self.request.query_params.get('area_id')
        area_nombre = self.request.query_params.get('area_nombre')
        period = self.request.query_params.get('periodo') or self.request.query_params.get('period')
        degree = self.request.query_params.get('grado') or self.request.query_params.get('degree')

        if area_id:
            qs = qs.filter(area_id=area_id)
        if area_nombre:
            qs = qs.filter(area__nombre__iexact=area_nombre)
        if period:
            qs = qs.filter(periodo=period)
        if degree:
            qs = qs.filter(grado=degree)

        return qs.order_by('id')

    # Respuestas con el mismo formato "message" que tenías
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({'message': 'Testimony Filter success', 'testimony': serializer.data}, status=status.HTTP_200_OK)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({'message': 'Objeto consultado', 'data': serializer.data}, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({'message': 'Creado exitosamente', 'data': serializer.data}, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response({'message': 'Actualización exitosa', 'data': serializer.data}, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({'message': 'Eliminado exitoso'}, status=status.HTTP_204_NO_CONTENT)


# Si aún tienes imports antiguos en algún lugar, puedes dejar estos alias opcionales:
TestimonioAPIView = TestimonioViewSet
TestimonyAPIView = TestimonioViewSet
