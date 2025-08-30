from django.contrib import admin
from .models import Proyecto


@admin.register(Proyecto)
class ProyectoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nombre',
        'estado_display',
        'area',
        'responsable_display',
        'fecha_inicio',
        'fecha_culminacion',
        'creado',
        'modificado',
    )
    search_fields = ('nombre', 'descripcion') 
    list_filter = ('area',)  
    ordering = ('-id',)      
    readonly_fields = ('creado', 'modificado')

  
    def creado(self, obj):
        # soporta ambos nombres
        return getattr(obj, 'fecha_creacion', None) or getattr(obj, 'created_date', None)
    creado.short_description = 'fecha_creacion'

    def modificado(self, obj):
        return getattr(obj, 'fecha_modificacion', None) or getattr(obj, 'modified_date', None)
    modificado.short_description = 'fecha_modificacion'

    def estado_display(self, obj):
        val = getattr(obj, 'estado', None)
        if isinstance(val, bool):
            return val
        return str(val) if val is not None else '-'
    estado_display.boolean = True
    estado_display.short_description = 'estado'

    def responsable_display(self, obj):
        # Muestra el responsable si existe el campo; si no fue :c
        if hasattr(obj, 'responsable') and getattr(obj, 'responsable') is not None:
            return str(getattr(obj, 'responsable'))
        return '-'
    responsable_display.short_description = 'responsable'
