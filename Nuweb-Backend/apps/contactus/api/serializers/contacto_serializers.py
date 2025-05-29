from django.core.exceptions import ValidationError
from django_recaptcha.fields import ReCaptchaField
from rest_framework import serializers
import re

from apps.contactus.models import ContactUs


def validate_telephone(value):
    pattern = r"^(9[0-9]{8}|0[1-9]{1}[0-9]{7})$"
    if not re.match(pattern, value):
        raise ValidationError("El número de teléfono no es válido")
    return value

def validate_email(value):
    # Lista de dominios permitidos
    allowed_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']

    # Extraer el dominio del correo electrónico
    domain = value.split('@')[-1]

    # Verificar si el dominio está en la lista de dominios permitidos
    if domain not in allowed_domains:
        raise ValidationError(f"El dominio {domain} no está permitido. Solo se permiten dominios como {', '.join(allowed_domains)}.")

    return value


class ContactUsSerializer(serializers.ModelSerializer):
    id_contact = serializers.IntegerField(required=False)
    telephone = serializers.CharField(validators=[validate_telephone])
    email = serializers.EmailField(validators=[validate_email])

    captcha = ReCaptchaField()

    class Meta:
        model = ContactUs
        exclude = ('state', 'created_date', 'modified_date')
