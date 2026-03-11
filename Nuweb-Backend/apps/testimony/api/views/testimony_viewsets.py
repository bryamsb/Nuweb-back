from rest_framework import viewsets, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied

from apps.testimony.models import Testimony
from apps.testimony.api.serializers.testimony_serializers import TestimonySerializer
from apps.area.models import Area


class TestimonyViewSet(viewsets.ModelViewSet):

    serializer_class = TestimonySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):

        user = self.request.user

        # para update/delete permitir acceder a todos
        if self.action in ['update', 'partial_update', 'destroy']:
            qs = Testimony.objects.all()
        else:
            qs = Testimony.objects.filter(state=True)

        if not user.is_authenticated:
            return self._apply_query_filters(qs)

        if getattr(user, "role", None) == "admin":
            return self._apply_query_filters(qs)

        area_nombre = user.get_area_nombre_by_role()

        if area_nombre:
            qs = qs.filter(area__nombre=area_nombre)

        return self._apply_query_filters(qs)

    def _apply_query_filters(self, qs):

        area = self.request.query_params.get('area')
        period = self.request.query_params.get('period')
        degree = self.request.query_params.get('degree')

        if area:
            qs = qs.filter(area_id=area)

        if period:
            qs = qs.filter(period=period)

        if degree:
            qs = qs.filter(degree=degree)

        return qs.order_by('id')

    # LIST
    def list(self, request, *args, **kwargs):

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)

        return Response({
            'message': 'Testimony Filter success',
            'testimony': serializer.data
        }, status=status.HTTP_200_OK)

    # RETRIEVE
    def retrieve(self, request, *args, **kwargs):

        instance = self.get_object()
        serializer = self.get_serializer(instance)

        return Response({
            'message': 'Objeto consultado',
            'data': serializer.data
        }, status=status.HTTP_200_OK)

    # CREATE
    def perform_create(self, serializer):

        user = self.request.user

        if not user.is_authenticated:
            raise ValidationError("User not authenticated")

        if getattr(user, "role", None) == "admin":

            provided_area = serializer.validated_data.get("area")

            if provided_area is None:
                raw_area = self.request.data.get("area")

                if raw_area:
                    try:
                        provided_area = Area.objects.get(pk=raw_area)
                    except Area.DoesNotExist:
                        raise ValidationError(f"Area id '{raw_area}' not found")

            if provided_area is None:
                raise ValidationError("Admin must provide area")

            serializer.save(area=provided_area)
            return

        area_nombre = user.get_area_nombre_by_role()

        if not area_nombre:
            raise ValidationError("User role has no area")

        try:
            area = Area.objects.get(nombre=area_nombre)
        except Area.DoesNotExist:
            raise ValidationError(f"Area '{area_nombre}' does not exist")

        serializer.save(area=area)

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        self.perform_create(serializer)

        return Response({
            'message': 'Creado exitosamente',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)

    # UPDATE
    def perform_update(self, serializer):

        instance = serializer.instance
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("User not authenticated")

        if getattr(user, "role", None) == "admin":
            serializer.save()
            return

        area_nombre = user.get_area_nombre_by_role()

        if instance.area.nombre != area_nombre:
            raise PermissionDenied("No permission to edit this testimony")

        serializer.save()

    def update(self, request, *args, **kwargs):

        partial = kwargs.pop('partial', False)

        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception=True)

        self.perform_update(serializer)

        return Response({
            'message': 'Actualización exitosa',
            'data': serializer.data
        }, status=status.HTTP_200_OK)

    # DELETE (soft delete)
    def perform_destroy(self, instance):

        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("User not authenticated")

        if getattr(user, "role", None) == "admin":
            instance.state = False
            instance.save()
            return

        area_nombre = user.get_area_nombre_by_role()

        if instance.area.nombre != area_nombre:
            raise PermissionDenied("No permission to delete this testimony")

        instance.state = False
        instance.save()

    def destroy(self, request, *args, **kwargs):

        instance = self.get_object()

        self.perform_destroy(instance)

        return Response({
            'message': 'Eliminado exitoso'
        }, status=status.HTTP_204_NO_CONTENT)