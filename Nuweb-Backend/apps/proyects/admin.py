from django.contrib import admin
from .models import Proyecto, ParticipacionProyecto


@admin.register(Proyecto)
class ProyectoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nombre',
        'area',
        'fecha_inicio',
        'fecha_culminacion',
        'state',
        'created_date',
        'modified_date'
    )
    search_fields = ('nombre', 'descripcion') 
    list_filter = ('area', 'state')  
    ordering = ('-created_date',)
    readonly_fields = ('created_date', 'modified_date', 'state')
    
    fieldsets = (
        ('Información básica', {
            'fields': ('nombre', 'descripcion', 'periodo')
        }),
        ('Fechas', {
            'fields': ('fecha_inicio', 'fecha_culminacion')
        }),
        ('Recursos', {
            'fields': ('imagen',)
        }),
        ('Relaciones', {
            'fields': ('area',)
        }),
        ('Auditoría', {
            'fields': ('state', 'created_date', 'modified_date'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ParticipacionProyecto)
class ParticipacionProyectoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'proyecto',
        'miembro',
        'responsabilidad',
        'fecha_ingreso',
        'estado'
    )
    search_fields = ('proyecto__nombre', 'miembro__nombre', 'responsabilidad') 
    list_filter = ('estado', 'responsabilidad', 'proyecto__area')
    ordering = ('-fecha_ingreso',)
    readonly_fields = ('fecha_ingreso',)
    
    fieldsets = (
        ('Información', {
            'fields': ('proyecto', 'miembro', 'responsabilidad')
        }),
        ('Detalles', {
            'fields': ('fecha_ingreso', 'estado')
        }),
    )
