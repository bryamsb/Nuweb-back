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

@receiver(post_save, sender=CustomUser)
def create_member_for_user(sender, instance, created, **kwargs):
    if created:

        if not instance.role:
            instance.role = 'otro'
            instance.save(update_fields=['role'])

        if instance.position == 'presidente':
            if instance.role != 'otro':
                instance.role = 'otro'
                instance.save(update_fields=['role'])

        member = Member(
            user=instance,
            name=instance.first_name,
            last_name=instance.last_name,
            info='',
            photo='',
            position=instance.position,
           
            

        )

        member.full_clean()   # <-- aquí explota si es inválido

        member.save()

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

    if instance.position == 'presidente':

        if user.role != 'otro':
            user.role = 'otro'
            user.save(update_fields=['role'])

        area = Area.objects.filter(name='Otros').first()
        if area:
            instance.area.set([area])