from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.core.viewsets.core_viewsets import BaseViewSet
from apps.activity.api.serializers.actividades_serializers import *


# Vista de los activity en general
class ActivityViewSet(BaseViewSet):
    serializer_class = ActivitySerializer
    model = Activity

    def get_queryset(self):
        """
        Filtra las actividades para que el usuario solo vea las relacionadas con su área asignada.
        """
        user = self.request.user

        # Si el usuario no está autenticado, devolver todas las actividades
        if not user.is_authenticated:
            return self.model.objects.all()

        # Obtener el nombre del área asociada al rol del usuario
        area_name = user.get_area_name_by_role()

        # Aplicar filtro solo si el rol pertenece al mapeo
        if area_name:
            return self.model.objects.filter(area__name=area_name)

        # Si no tiene rol o área, devolver todas las actividades
        return self.model.objects.all()

    def perform_create(self, serializer):
        # Validar que el nombre sea único
        name = self.request.data.get('name')
        if Activity.objects.filter(name=name).exists():
            raise ValidationError({"detail": f"Ya existe una actividad con el nombre '{name}'."})

        # Validar que el usuario esté autenticado
        user = self.request.user
        if not user.is_authenticated:
            raise serializers.ValidationError("El usuario no está autenticado.")

        # Obtener el área según el rol del usuario
        area_name = user.get_area_name_by_role()
        if not area_name:
            raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

        # Validar que el área existe
        area = Area.objects.filter(name=area_name).first()
        if not area:
            raise serializers.ValidationError(f"El área '{area_name}' no existe.")

        # Datos de redes sociales
        social_network_data = self.request.data.get('social_network', {})
        sponsors_data = self.request.data.get('sponsors', [])

        # Iniciar una transacción
        with transaction.atomic():
            # Crear SocialNetwork
            social_network = None
            if social_network_data:
                social_network_fields = {key: value for key, value in social_network_data.items() if value}
                social_network = SocialNetwork.objects.create(**social_network_fields)

            # Crear actividad asignando el área automáticamente
            activity = serializer.save(social_network=social_network, area=area)

            # Asociar sponsors
            if sponsors_data:
                sponsor_instances = []
                for sponsor_data in sponsors_data:
                    sponsor_instance, created = Sponsor.objects.get_or_create(
                        name=sponsor_data['name'],
                        defaults=sponsor_data
                    )
                    sponsor_instances.append(sponsor_instance)

                # Asociar los patrocinadores a la actividad
                activity.sponsors.set(sponsor_instances)








# from django.db import transaction
# from rest_framework.exceptions import ValidationError

# from apps.core.viewsets.core_viewsets import BaseViewSet
# from apps.activity.api.serializers.actividades_serializers import *


# # Vista de los activity en general
# class ActivityViewSet(BaseViewSet):
#     serializer_class = ActivitySerializer
#     model = Activity

#     def get_queryset(self):
#         """
#         Devuelve todas las actividades sin filtrar, sin importar el estado de autenticación o el área asignada al usuario.
#         """
#         # Devuelve todas las actividades sin ninguna condición adicional
#         return self.model.objects.all()

#     def perform_create(self, serializer):
#         # Validar que el nombre sea único
#         name = self.request.data.get('name')
#         if Activity.objects.filter(name=name).exists():
#             raise ValidationError({"detail": f"Ya existe una actividad con el nombre '{name}'."})

#         # Validar que el usuario esté autenticado
#             user = self.request.user
#             if not user.is_authenticated:
#                 raise serializers.ValidationError("El usuario no está autenticado.")

#         # Obtener el área según el rol del usuario
#         area_name = 'RRPP'
#         # area_name = user.get_area_name_by_role()
#         if not area_name:
#             raise serializers.ValidationError("El rol del usuario no tiene un área asignada.")

#         # Validar que el área existe
#         area = Area.objects.filter(name=area_name).first()
#         if not area:
#             raise serializers.ValidationError(f"El área '{area_name}' no existe.")

#         # Datos de redes sociales
#         social_network_data = self.request.data.get('social_network', {})
#         sponsors_data = self.request.data.get('sponsors', [])

#         # Iniciar una transacción
#         with transaction.atomic():
#             # Crear SocialNetwork
#             social_network = None
#             if social_network_data:
#                 social_network_fields = {key: value for key, value in social_network_data.items() if value}
#                 social_network = SocialNetwork.objects.create(**social_network_fields)

#             # Crear actividad asignando el área automáticamente
#             activity = serializer.save(social_network=social_network, area=area)

#             # Asociar sponsors
#             if sponsors_data:
#                 sponsor_instances = []
#                 for sponsor_data in sponsors_data:
#                     sponsor_instance, created = Sponsor.objects.get_or_create(
#                         name=sponsor_data['name'],
#                         defaults=sponsor_data
#                     )
#                     sponsor_instances.append(sponsor_instance)

#                 # Asociar los patrocinadores a la actividad
#                 activity.sponsors.set(sponsor_instances)
