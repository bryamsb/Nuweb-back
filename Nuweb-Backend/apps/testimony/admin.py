from django.contrib import admin
from apps.testimony.models import Testimony


@admin.register(Testimony)
class TestimonioAdmin(admin.ModelAdmin):

    list_display = ('id', 'name', 'area', 'period', 'degree')

    search_fields = ('name', 'testimony', 'period', 'degree')

    list_filter = ('area', 'degree', 'period')