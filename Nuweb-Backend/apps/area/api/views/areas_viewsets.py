from rest_framework.views import APIView
from apps.area.models import Area
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404

from apps.area.api.serializers.areas_serializers import *
from apps.core.viewsets.core_viewsets import BaseViewSet
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework.permissions import AllowAny


# Vista de todas las Areas
class AreaViewSet(BaseViewSet):
    
    serializer_class = AreaSerializer
    model = Area

    def destroy(self, request, *args, **kwargs):
        return Response(
            {'detail': 'No tienes permiso para eliminar el área.'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.model.objects.all()

        area_name = user.get_area_name_by_role()

        if area_name:
            return self.model.objects.filter(name=area_name)

        return self.model.objects.all()

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise serializers.ValidationError("El usuario no está autenticado.")

        area_name = user.get_area_name_by_role()

        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        if Area.objects.filter(name=area_name).exists():
            raise serializers.ValidationError(f"El área '{area_name}' ya existe.")

        serializer.save(name=area_name)

    # -----------------------------
    # FUNCIONES EXTRA DEL REPO
    # -----------------------------

    @action(detail=False, methods=['get'], url_path='simplificado')
    def simplificado(self, request):
        """
        Lista simple de áreas activas
        """
        queryset = self.model.objects.filter(status="Active")
        serializer = AreaSimpleSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='mi-area')
    def mi_area(self, request):
        """
        Retorna el área asociada al usuario autenticado.
        """
        user = request.user

        if not user.is_authenticated:
            return Response(
                {
                    "user": "anonymous",
                    "area": None,
                    "message": "User not authenticated."
                },
                status=status.HTTP_200_OK
            )

        area_name = user.get_area_name_by_role()

        if not area_name:
            return Response(
                {
                    "user": user.username,
                    "area": None,
                    "message": "User role has no area assigned."
                },
                status=status.HTTP_200_OK
            )

        area = Area.objects.filter(name=area_name).first()

        if not area:
            return Response(
                {
                    "user": user.username,
                    "area": None,
                    "message": f"Area '{area_name}' not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {
                "user": user.username,
                "area": {
                    "id": area.id,
                    "name": area.name
                }
            },
            status=status.HTTP_200_OK
        )


# Vista de la informacion de los miembros
class MemberViewSet(BaseViewSet):
    serializer_class = MemberSerializer
    model = Member

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.model.objects.all()

        area_name = user.get_area_name_by_role()

        if area_name:
            return self.model.objects.filter(area__name=area_name)

        return self.model.objects.all()

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise serializers.ValidationError("El usuario no está autenticado.")

        area_name = user.get_area_name_by_role()

        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        area = Area.objects.filter(name=area_name).first()

        if not area:
            raise serializers.ValidationError(f"El área '{area_name}' no existe.")

        name = self.request.data.get('name')
        last_name = self.request.data.get('last_name')

        if Member.objects.filter(name=name, last_name=last_name).exists():
            raise ValidationError(
                f"Ya existe un miembro con el nombre '{name}' y apellido '{last_name}'."
            )

        member = serializer.save()
        member.area = area
        member.save()

    # -----------------------------
    # FUNCIÓN EXTRA DEL REPO
    # -----------------------------

    @action(detail=True, methods=["post"], url_path="assign-area")
    def assign_area(self, request, pk=None):

        try:
            authenticated_member = Member.objects.get(user=request.user)
        except Member.DoesNotExist:
            return Response(
                {"detail": "Authenticated user is not linked to a member."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if authenticated_member.role not in ["President", "Director"]:
            return Response(
                {"detail": "You do not have permission to assign an area."},
                status=status.HTTP_403_FORBIDDEN,
            )

        member = get_object_or_404(Member, pk=pk)

        area_id = request.data.get("area_id")

        if not area_id:
            return Response(
                {"detail": "Field area_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        area = get_object_or_404(Area, pk=area_id)

        member.area = area
        member.save()

        return Response(
            {
                "detail": f"Area '{area.name}' assigned to member '{member.name}'.",
                "member": MemberSerializer(member).data,
            },
            status=status.HTTP_200_OK,
        )

class AreaDetailByNameView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):

        name = request.GET.get('name')

        if not name:
            return Response(
                {"error": "Parameter 'name' required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        area = Area.objects.filter(name=name).first()

        if not area:
            area = Area.objects.filter(name__iexact=name).first()

        if not area:
            area = Area.objects.filter(name__icontains=name).first()

        if not area:
            return Response(
                {"error": f"Area '{name}' not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = AreaSerializer(area)

        return Response(serializer.data)