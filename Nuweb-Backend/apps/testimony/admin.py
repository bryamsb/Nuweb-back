from django.contrib import admin

from apps.testimony.models import *

# Register your models here.
@admin.register(Testimonio)
class TestimonioAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'area', 'periodo', 'grado')
    search_fields = ('nombre', 'testimonio', 'periodo', 'grado')
    list_filter = ('area', 'grado', 'periodo')