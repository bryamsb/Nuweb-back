from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.users.models import CustomUser
from django.core.exceptions import ValidationError

from apps.area.models import Member, Area

ROLE_AREA_MAPPING = {
    'otro': 'Otros',
    'proyectos': 'Proyectos',
    'academica': 'Academica',
    'marketing': 'Marketing',
    'gth': 'GTH',
    'relaciones-publicas': 'RRPP',
    'logistica-y-finanzas': 'LYF',
}

USER_TO_MEMBER_POSITION = {
    'presidente': 'president',
    'director': 'director',
    'subdirector': 'subdirector',
    'miembro': 'member',
    'externo': 'external',
}

VALID_ROLES = [
    'otro', 'proyectos', 'academica', 'marketing', 'gth', 'relaciones-publicas', 'logistica-y-finanzas'
]

VALID_POSITIONS = [
    'presidente', 'director', 'subdirector', 'miembro', 'externo'
]

@receiver(post_save, sender=CustomUser)
def create_member_for_user(sender, instance, created, **kwargs):
        if not created:
            return
        
        if not instance.role:
            instance.role = 'otro'  # por defecto si no se especifica

        if instance.role.lower() not in VALID_ROLES:
            raise ValidationError(
                f"Role inválido: '{instance.role}'. Opciones válidas: {', '.join(VALID_ROLES)}"
            )

        
        
        user_position = instance.position if instance.position else 'externo'

        if user_position.lower() not in VALID_POSITIONS:
            raise ValidationError(
                f"Position inválido: '{user_position}'. Opciones válidas: {', '.join(VALID_POSITIONS)}"
            )

        if user_position.lower() == 'presidente':
            instance.role = 'otro'
            instance.save(update_fields=['role'])
            instance.refresh_from_db()

        USER_TO_MEMBER_POSITION = {
        'presidente': 'president',
        'director': 'director',
        'subdirector': 'subdirector',
        'miembro': 'member',
        'externo': 'external',
    }

        if instance.role == 'otro':
            if user_position.lower() == 'presidente':
                mapped_position = 'president'
            else:
                mapped_position = 'external'
        else:
            mapped_position = USER_TO_MEMBER_POSITION.get(user_position.lower(), 'external')

        member = Member(
            user=instance,
            name=instance.first_name,
            last_name=instance.last_name,
            info='',
            photo='',
            position=mapped_position,
           
            

        )

        member.full_clean()   # <-- aqu� explota si es inv�lido

        member.save()

        ROLE_AREA_MAPPING = {
        'otro': 'Otros',
        'proyectos': 'Proyectos',
        'academica': 'Academica',
        'marketing': 'Marketing',
        'gth': 'GTH',
        'relaciones-publicas': 'RRPP',
        'logistica-y-finanzas': 'LYF',
    }

        area_name = ROLE_AREA_MAPPING.get(instance.role)

        if area_name:
            area = Area.objects.filter(name=area_name).first()
            if area:
                member.area = area
                member.save(update_fields=['area'])

@receiver(post_save, sender=Member)
def sync_user_role_when_president(sender, instance, **kwargs):

    user = instance.user
    if not user:
        return

    if instance.position == 'president':   # <-- corregido

        if user.role != 'otro':
            user.role = 'otro'
            user.save(update_fields=['role'])

        area = Area.objects.filter(name='Otros').first()

        if area:
            instance.area = area   # <-- corregido
            instance.save(update_fields=['area'])