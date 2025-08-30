from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.proyects.models import Proyecto, ParticipacionProyecto
from apps.proyects.api.serializers.proyecto_serializer import (
    ProyectoSerializer, ParticipacionProyectoSerializer
)


class ProyectoViewSet(viewsets.ModelViewSet):
    queryset = Proyecto.objects.all()
    serializer_class = ProyectoSerializer

    def destroy(self, request, *args, **kwargs):
        return Response({"error": "No se permite eliminar proyectos."}, status=status.HTTP_400_BAD_REQUEST)

    def perform_create(self, serializer):
        serializer.save()


class ParticipacionProyectoViewSet(viewsets.ModelViewSet):
    queryset = ParticipacionProyecto.objects.all()
    serializer_class = ParticipacionProyectoSerializer


#Buscar el proyecto por su nombre creo, no sé muy bien q es :(
class ProyectoDetailByNameView(APIView):
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'nombre',
                openapi.IN_QUERY,
                description="Nombre del proyecto",
                type=openapi.TYPE_STRING,
                required=True
            )
        ],
        responses={200: "Detalle del proyecto"}
    )
    def get(self, request, *args, **kwargs):
        nombre = request.query_params.get('nombre')
        if not nombre:
            return Response({"error": "Parámetro 'nombre' requerido."}, status=status.HTTP_400_BAD_REQUEST)

        proyecto = Proyecto.objects.filter(nombre=nombre).first()
        if not proyecto:
            return Response({"error": f"No se encontró el proyecto '{nombre}'."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProyectoSerializer(proyecto)
        return Response(serializer.data)

#Lista proyectos por área
class ProyectoListByAreaView(APIView):
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'area_id',
                openapi.IN_QUERY,
                description="ID del área",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ],
        responses={200: "Lista de proyectos del área"}
    )
    def get(self, request, *args, **kwargs):
        area_id = request.query_params.get('area_id')
        if not area_id:
            return Response({"error": "Parámetro 'area_id' requerido."}, status=status.HTTP_400_BAD_REQUEST)

        proyectos = Proyecto.objects.filter(area_id=area_id)
        serializer = ProyectoSerializer(proyectos, many=True)
        return Response(serializer.data)
