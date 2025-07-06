from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from apps.core.permissions.role_permission import RolePermission, IsRoleAreaOwner
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import AllowAny


class BaseViewSet(viewsets.ModelViewSet):
    serializer_class = None
    model = None

    permission_classes = [AllowAny]
    # permission_classes = [IsAuthenticatedOrReadOnly, RolePermission, IsRoleAreaOwner]

    def get_queryset(self):
        return self.model.objects.filter(state=True)

    def get_object(self):
        """
        Permite que el PK sea insensible a mayúsculas/minúsculas.
        Verifica permisos explícitos basados en el área antes de retornar el objeto.
        """
        # Obtener el valor del PK desde la URL
        pk = self.kwargs.get(self.lookup_field)

        # Determinar si el PK es un número entero
        if pk.isdigit():  # Para enteros
            filter_kwargs = {self.lookup_field: int(pk)}
        else:  # Para texto
            filter_kwargs = {f"{self.lookup_field}__iexact": pk}

        # Buscar el objeto en el queryset
        queryset = self.filter_queryset(self.get_queryset())

        # Buscar el objeto de manera más explícita
        obj = queryset.filter(**filter_kwargs).first()

        # Si no se encuentra el objeto, lanzar una excepción NotFound
        if not obj:
            raise NotFound("El objeto solicitado no existe o no coincide con los criterios de búsqueda.")

        # Verificar permisos explícitos
        self.check_object_permissions(self.request, obj)
        return obj

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        message = f"Lista {self.model.__name__}"
        return Response({'message': message, 'data': serializer.data}, status=200)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            #serializer.save()

            self.perform_create(serializer) # Llamar a `perform_create`, que realiza la lógica personalizada (asignación de 'name')
            message = "Creado exitosamente"
            return Response({'message': message, 'data': serializer.data}, status=201)
        else:
            return Response(serializer.errors, status=400)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        message = "Se recuperó el objeto consultado"
        return Response({'message': message, 'data': serializer.data}, status=200)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            message = "Actualización exitosa"
            return Response({'message': message, 'data': serializer.data}, status=200)
        else:
            return Response(serializer.errors, status=400)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        message = "Eliminado exitoso"
        return Response({'message': message}, status=204)
