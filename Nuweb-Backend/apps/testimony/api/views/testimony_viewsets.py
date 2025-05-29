from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView

from apps.core.permissions.role_permission import *
from apps.testimony.api.serializers.testimony_serializers import TestimonySerializer
from apps.testimony.models import Testimony


class TestimonyAPIView(APIView):
    serializer_class = TestimonySerializer

    permission_classes = [IsAuthenticatedOrReadOnly, RolePermission, IsRoleAreaOwner, PositionPermission]

    def get_object(self, pk):
        try:
            return Testimony.objects.get(pk=pk, state=True)
        except Testimony.DoesNotExist:
            return None

    def get(self, request, pk=None):
        if pk:
            instance = self.get_object(pk)
            if instance is not None:
                serializer = self.serializer_class(instance)
                message = "Objeto consultado"
                return Response({'message': message, 'data': serializer.data}, status=200)
            else:
                message = "Objeto no encontrado"
                return Response({'message': message}, status=404)

        queryset = Testimony.objects.filter(state=True)

        area = request.query_params.get('area')
        period = request.query_params.get('periodo')
        degree = request.query_params.get('grado')

        if area:
            queryset = queryset.filter(area=area)
        if period:
            queryset = queryset.filter(periodo=period)
        if degree:
            queryset = queryset.filter(grado=degree)

        serializer = self.serializer_class(queryset, many=True)

        response_data = {
            'message': 'Testimony Filter success',
            'testimony': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            serializer.save()
            message = "Creado exitosamente"
            return Response({'message': message, 'data': serializer.data}, status=201)
        else:
            return Response(serializer.errors, status=400)

    def put(self, request, pk, *args, **kwargs):
        instance = self.get_object(pk)
        if instance is not None:
            serializer = self.serializer_class(instance, data=request.data)
            if serializer.is_valid():
                serializer.save()
                message = "Actualización exitosa"
                return Response({'message': message, 'data': serializer.data}, status=200)
            else:
                return Response(serializer.errors, status=400)
        else:
            message = "Objeto no encontrado"
            return Response({'message': message}, status=404)

    def delete(self, request, pk, *args, **kwargs):
        instance = self.get_object(pk)
        if instance is not None:
            instance.delete()
            message = "Eliminado exitoso"
            return Response({'message': message}, status=204)
        else:
            message = "Objeto no encontrado"
            return Response({'message': message}, status=404)
