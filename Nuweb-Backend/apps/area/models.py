from django.db import models

from apps.core.models.AuditableModel import AuditableModel
from apps.socialnetwork.models import SocialNetwork


class Area(models.Model):
    ESTADO_CHOICES = [
        ('Activa', 'Activa'),
        ('Inactiva', 'Inactiva'),
    ]
    nombre = models.CharField(max_length=100, unique=True)
    objetivos = models.TextField()
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='Activa')
    fecha_creacion = models.DateField(auto_now_add=True)
    imagen = models.URLField(max_length=500, blank=True)

    def save(self, *args, **kwargs):
        # Solo verificar si es una actualización (cuando el objeto ya tiene pk)
        if self.pk:
            try:
                orig = Area.objects.get(pk=self.pk)
                if self.nombre != orig.nombre:
                    raise ValueError("No puedes modificar el área asignada.")
            except Area.DoesNotExist:
                pass  # El objeto aún no existe, no hace falta verificar en este caso

        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.name}'

    class Meta:
        verbose_name = 'Área'


class Member(AuditableModel):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150)
    estado = models.CharField(max_length=50, choices=[
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
        ('suspendido', 'Suspendido'),
    ], default='activo')
    informacion = models.TextField(null=True, blank=True)
    foto = models.URLField(null=True, blank=True)
    fecha_ingreso = models.DateField(auto_now_add=True)  # se guarda automáticamente la fecha de creación
    ciclo_relativo = models.IntegerField(null=True, blank=True)

    # Relaciones
    rol = models.ForeignKey('Rol', on_delete=models.CASCADE, related_name='miembros')
    area = models.ForeignKey('Area', on_delete=models.CASCADE, related_name='miembros')

    class Meta:
        verbose_name = 'Miembro'
        verbose_name_plural = 'Miembros'

    def __str__(self):
        return f"{self.nombre} ({self.rol})"

#Adal puse esto para q funcione (full IA)    
class Rol(AuditableModel):

    ESTADO_CHOICES = [
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
    ]
    
    NIVEL_JERARQUIA_CHOICES = [
        (1, 'Directivo'),
        (2, 'Coordinador'),
        (3, 'Líder de Equipo'),
        (4, 'Miembro Regular'),
        (5, 'Miembro Junior'),
    ]
    
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='activo')
    nivel_jerarquia = models.IntegerField(
        choices=NIVEL_JERARQUIA_CHOICES, 
        default=4,
        help_text="Nivel jerárquico del rol (1=más alto, 5=más bajo)"
    )
    
    # Permisos específicos del rol
    puede_crear_proyectos = models.BooleanField(default=False)
    puede_asignar_tareas = models.BooleanField(default=False)
    puede_aprobar_presupuestos = models.BooleanField(default=False)
    puede_gestionar_miembros = models.BooleanField(default=False)
    puede_ver_reportes = models.BooleanField(default=True)
    
    # Configuración adicional
    requiere_aprobacion = models.BooleanField(
        default=False,
        help_text="Si las acciones de este rol requieren aprobación"
    )
    limite_presupuesto = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="Límite máximo de presupuesto que puede manejar"
    )
    
    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
        ordering = ['nivel_jerarquia', 'nombre']
    
    def _str_(self):
        return self.nombre
    
    def save(self, *args, **kwargs):
        # Validación personalizada si es necesario
        if self.pk:
            try:
                orig = Rol.objects.get(pk=self.pk)
                # Verificar si hay miembros asignados antes de cambiar estado a inactivo
                if self.estado == 'inactivo' and orig.estado == 'activo':
                    if self.miembros.filter(estado='activo').exists():
                        raise ValueError("No puedes desactivar un rol que tiene miembros activos asignados.")
            except Rol.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
    
    @property
    def miembros_activos_count(self):
        """Retorna el número de miembros activos con este rol"""
        return self.miembros.filter(estado='activo').count()
    
    @property
    def es_directivo(self):
        """Verifica si el rol es de nivel directivo"""
        return self.nivel_jerarquia <= 2
    
    def puede_gestionar_rol(self, otro_rol):
        """Verifica si este rol puede gestionar otro rol basado en la jerarquía"""
        return self.nivel_jerarquia < otro_rol.nivel_jerarquia