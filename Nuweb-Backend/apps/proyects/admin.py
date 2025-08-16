from django.contrib import admin
from apps.proyects.models import Proyecto


class ProyectoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'estado', 'area', 'responsable', 'fecha_inicio', 'fecha_culminacion')
    list_filter = ('estado', 'area')
    search_fields = ('nombre', 'objetivos')
    ordering = ('-fecha_creacion',)
    readonly_fields = ('fecha_creacion', 'fecha_modificacion')


admin.site.register(Proyecto, ProyectoAdmin)
