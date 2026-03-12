from rest_framework import viewsets, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from apps.testimony.models import Testimony
from apps.testimony.api.serializers.testimony_serializers import TestimonySerializer


class TestimonyViewSet(viewsets.ModelViewSet):

    serializer_class = TestimonySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):

        user = self.request.user

        qs = Testimony.objects.filter(state=True)

        if not user.is_authenticated:
            return qs.order_by('id')

        if getattr(user, "role", None) == "admin":
            return qs.order_by('id')

        area_nombre = user.get_area_nombre_by_role()

        if area_nombre:
            qs = qs.filter(area__name=area_nombre)

        return qs.order_by('id')

    # LIST
    def list(self, request, *args, **kwargs):

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)

        return Response({
            'message': 'Testimony Filter success',
            'testimony': serializer.data
        }, status=status.HTTP_200_OK)

    # CREATE
    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save()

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

        if instance.area and instance.area.name != area_nombre:
            raise PermissionDenied("No permission to edit this testimony")

        serializer.save()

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

        if instance.area and instance.area.name != area_nombre:
            raise PermissionDenied("No permission to delete this testimony")

        instance.state = False
        instance.save()