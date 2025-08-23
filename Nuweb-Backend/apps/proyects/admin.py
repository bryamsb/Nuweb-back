from django.contrib import admin
from .models import Proyecto


@admin.register(Proyecto)
class ProyectoAdmin(admin.ModelAdmin):
    """
    Admin robusto ante cambios de modelo:
    - Muestra 'creado' y 'modificado' leyendo fecha_creacion/fecha_modificacion
      o, si no existen, created_date/modified_date (típico de AuditableModel).
    - 'estado_display' soporta BooleanField o CharField (activo/finalizado).
    - 'responsable_display' no rompe si el campo 'responsable' no existe.
    """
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
    search_fields = ('nombre', 'descripcion')  # evita 'objetivos' si no existe
    list_filter = ('area',)  # si tu modelo TIENE 'estado' y quieres filtrar, añade 'estado' aquí
    ordering = ('-id',)      # evita ordenar por 'fecha_creacion' si no existe
    readonly_fields = ('creado', 'modificado')

    # --------- getters seguros ---------
    def creado(self, obj):
        # soporta ambos nombres de campo
        return getattr(obj, 'fecha_creacion', None) or getattr(obj, 'created_date', None)
    creado.short_description = 'fecha_creacion'

    def modificado(self, obj):
        return getattr(obj, 'fecha_modificacion', None) or getattr(obj, 'modified_date', None)
    modificado.short_description = 'fecha_modificacion'

    def estado_display(self, obj):
        val = getattr(obj, 'estado', None)
        # Si es booleano, que el admin lo muestre como check
        if isinstance(val, bool):
            return val
        # Si es string (p.ej. 'activo'/'finalizado'), muestra el texto
        return str(val) if val is not None else '-'
    estado_display.boolean = True
    estado_display.short_description = 'estado'

    def responsable_display(self, obj):
        # Muestra el responsable si existe el campo; si no, '-'
        if hasattr(obj, 'responsable') and getattr(obj, 'responsable') is not None:
            return str(getattr(obj, 'responsable'))
        return '-'
    responsable_display.short_description = 'responsable'
