from django.contrib import admin
from .models import Evento, Calendario


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'area', 'fecha_inicio', 'fecha_fin', 'estado', 'es_evento']
    list_filter = ['tipo', 'estado', 'area', 'es_evento', 'created_date']
    search_fields = ['nombre', 'descripcion']
    readonly_fields = ['created_date', 'modified_date']
    
    fieldsets = (
        ('Información básica', {
            'fields': ('nombre', 'tipo', 'descripcion', 'objetivos')
        }),
        ('Fechas', {
            'fields': ('fecha_inicio', 'fecha_fin')
        }),
        ('Enlaces y recursos', {
            'fields': ('registration_link', 'imagen')
        }),
        ('Relaciones', {
            'fields': ('area', 'social_network')
        }),
        ('Estado', {
            'fields': ('estado', 'es_evento')
        }),
        ('Auditoría', {
            'fields': ('created_date', 'modified_date'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Calendario)
class CalendarioAdmin(admin.ModelAdmin):
    list_display = ['evento', 'fecha_inicio', 'fecha_fin', 'ubicacion', 'es_virtual']
    list_filter = ['es_virtual', 'fecha_inicio']
    search_fields = ['evento__nombre', 'ubicacion']
    readonly_fields = ['created_date', 'modified_date']