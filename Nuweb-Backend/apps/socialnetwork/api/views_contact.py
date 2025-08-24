from django.core.mail import EmailMessage
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers_contact import ContactFormSerializer

class ContactFormAPIView(APIView):
    permission_classes = [AllowAny]  # importante: tu DEFAULT es IsAuthenticated

    def post(self, request):
        serializer = ContactFormSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        subject = "Ha llegado un nuevo mensaje"
        body = (
            "Un usuario acaba de contactarnos, sus datos son:\n"
            f"-> Nombre: {data['name']}\n"
            f"-> Correo: {data['email']}\n"
            + (f"-> Teléfono: {data['telephone']}\n" if data.get('telephone') else "")
            + "\nNos ha escrito lo siguiente:\n"
            f"{data['message']}"
        )

        email = EmailMessage(
            subject=subject,
            body=body,
            to=["alain.campomanes.c@uni.pe"],  # <-- cambia destinatarios aquí
        )

        try:
            email.send()
            return Response({"detail": "Mensaje enviado correctamente"}, status=status.HTTP_201_CREATED)
        except Exception:
            return Response({"detail": "Error al enviar el mensaje"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
