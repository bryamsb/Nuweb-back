from django.core.exceptions import ValidationError
from rest_framework import serializers

from apps.contactus.models import *


class ContactUsSerializer(serializers.ModelSerializer):
    id_contact = serializers.IntegerField(required=False)
    class Meta:
        model = ContactUs
        exclude = ('state', 'created_date', 'modified_date')
