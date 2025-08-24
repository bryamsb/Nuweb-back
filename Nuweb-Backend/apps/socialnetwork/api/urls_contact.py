from django.urls import path
from .views_contact import ContactFormAPIView

urlpatterns = [
    path('contact-form/', ContactFormAPIView.as_view(), name='contact_form'),
]
