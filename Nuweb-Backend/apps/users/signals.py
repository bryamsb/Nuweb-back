from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.users.models import CustomUser
from apps.area.models import Member, Area


USER_TO_MEMBER_POSITION = {
    'presidente': 'president',
    'director': 'director',
    'subdirector': 'subdirector',
    'miembro': 'member',
    'externo': 'external',
}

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

    if not created:
        return

    user_position = instance.position or 'externo'
    mapped_position = USER_TO_MEMBER_POSITION.get(user_position, 'external')

    member, _ = Member.objects.get_or_create(
        user=instance,
        defaults={
            "name": instance.first_name,
            "last_name": instance.last_name,
            "info": "",
            "photo": "",
            "position": mapped_position,
        }
    )

    area_name = instance.get_area_name_by_role()

    if area_name:
        area, _ = Area.objects.get_or_create(name=area_name)
        #FIX: asignar sobre el objeto y guardar,
        # en vez de filter().update() que no actualiza el objeto en memoria
        member.area = area
        member.save()