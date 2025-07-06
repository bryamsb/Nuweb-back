from django.core.mail import EmailMessage
from rest_framework.decorators import action

from apps.core.viewsets.core_viewsets import BaseViewSet
from apps.contactus.api.serializers.contacto_serializers import *

from rest_framework.response import Response
from rest_framework import status


class ContactUsViewSet(BaseViewSet):
    serializer_class = ContactUsSerializer
    model = ContactUs

    @action(detail=False, methods=["POST"], url_path="contact-form")
    def contactForm(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            instance = serializer.save()

            name = instance.name
            email = instance.email
            telephone = instance.telephone
            message = instance.message

            to_email = ["alain.campomanes.c@uni.pe"]
            subject = "Ha llegado un nuevo mensaje"
            body = f"Un usuario acaba de contactarnos, sus datos son los siguientes:\n->Nombre: {name}\n->Correo: {email}\n"

            if telephone:
                body += f"->Telefono: {telephone}\n"

            body += f"\nNos ha escrito lo siguiente:\n{message}"

            email = EmailMessage(
                subject=subject,
                body=body,
                to=to_email,
            )

            try:
                email.send()
                return Response({"detail": "Mensaje enviado correctamente"}, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"detail": "Error al enviar el mensaje"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)