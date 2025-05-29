import logging
from django.core.mail import send_mail
from django.conf import settings
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from apps.contactus.api.serializers.contacto_serializers import ContactUsSerializer
from smtplib import SMTPException
from socket import gaierror

# Configurar logger
logger = logging.getLogger(__name__)

class ContactUsView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = ContactUsSerializer(data=request.data)
        if serializer.is_valid():
            instance = serializer.save()

            name = instance.name
            email = instance.email
            telephone = instance.telephone
            message = instance.message

            to_email = ["nuwebprueba@gmail.com"] # Emisor
            subject = "CONTACTO - NUWEB"
            body = f"Un usuario acaba de contactarnos, sus datos son los siguientes:\n->Nombre: {name}\n->Correo: {email}\n"

            if telephone:
                body += f"->Telefono: {telephone}\n"

            body += f"\nNos ha escrito lo siguiente:\n{message}"

            try:
                # Intentar enviar el correo
                send_mail(
                    subject,
                    body,
                    settings.DEFAULT_FROM_EMAIL,  # Usar el correo configurado en settings.py
                    to_email,
                    fail_silently=False,  # Vamos a capturar errores explícitamente en lugar de hacerlo silenciosamente
                )
                return Response({"detail": "Mensaje enviado correctamente"}, status=status.HTTP_201_CREATED)

            except SMTPException as smtp_error:
                # Error relacionado con SMTP (servidor de correo)
                logger.error(f"Error al enviar correo (SMTP): {smtp_error}")
                return Response({"detail": "No se pudo conectar al servidor de correo. Intente más tarde."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            except gaierror as dns_error:
                # Error relacionado con la conexión a la red (por ejemplo, fallo DNS)
                logger.error(f"Error al enviar correo (DNS): {dns_error}")
                return Response({"detail": "Error de conexión al servidor de correo. Verifique su conexión a internet."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            except Exception as e:
                # Capturar cualquier otro tipo de excepción
                logger.error(f"Error inesperado al enviar correo: {e}")
                return Response({"detail": "Error al enviar el mensaje. Intente más tarde."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Si los datos del serializer no son válidos
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
