from django.contrib import admin
from .models import Evento, EventInstance


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'area', 'fecha_inicio', 'fecha_fin', 'estado']
    list_filter = ['tipo', 'estado', 'area', 'created_date']
    search_fields = ['nombre', 'descripcion']
    readonly_fields = ['created_date', 'modified_date']

    fieldsets = (
        ('Información básica', {
            'fields': ('nombre', 'tipo', 'descripcion', 'objetivos')
        }),
        ('Fechas (resumen del evento)', {
            'fields': ('fecha_inicio', 'fecha_fin')
        }),
        ('Enlaces y recursos', {
            'fields': ('link_inscripcion', 'imagen')
        }),
        ('Relaciones', {
            'fields': ('area', 'social_network')
        }),
        ('Estado', {
            'fields': ('estado',)
        }),
        ('Auditoría', {
            'fields': ('created_date', 'modified_date'),
            'classes': ('collapse',)
        }),
    )


@admin.register(EventInstance)
class EventInstanceAdmin(admin.ModelAdmin):
    list_display = ['evento', 'fecha_inicio', 'fecha_fin', 'ubicacion', 'es_virtual', 'link_reunion']
    list_filter = ['es_virtual', 'fecha_inicio']
    search_fields = ['evento__nombre', 'ubicacion']
    readonly_fields = ['created_date', 'modified_date']
    fieldsets = (
        (None, {
            'fields': ('evento', 'fecha_inicio', 'fecha_fin', 'ubicacion', 'es_virtual', 'link_reunion')
        }),
        ('Auditoría', {
            'fields': ('created_date', 'modified_date'),
            'classes': ('collapse',)
        }),
    )
