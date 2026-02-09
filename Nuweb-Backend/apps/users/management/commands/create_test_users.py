"""
Management command to create test users for the application.
Usage: python manage.py create_test_users
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.area.models import Area

User = get_user_model()


class Command(BaseCommand):
    help = 'Creates test users for different roles'

    def handle(self, *args, **options):
        # Crear usuario admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@nucleo.com',
                'first_name': 'Administrador',
                'last_name': 'Sistema',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Usuario admin creado: admin / admin123'))
        else:
            self.stdout.write(self.style.WARNING(f'⚠ Usuario admin ya existe'))

        # Crear usuarios para cada área
        areas_roles = {
            'proyectos': 'Proyectos',
            'academica': 'Académica',
            'gth': 'GTH',
            'relaciones-publicas': 'RRPP',
            'marketing': 'Marketing',
            'logistica-y-finanzas': 'LyF'
        }

        for role_key, area_name in areas_roles.items():
            username = role_key.replace('-', '_')
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@nucleo.com',
                    'first_name': f'Director',
                    'last_name': area_name,
                    'role': role_key,
                    'is_staff': False,
                    'is_superuser': False
                }
            )
            if created:
                user.set_password('123456')
                user.save()
                self.stdout.write(self.style.SUCCESS(f'✓ Usuario {username} creado: {username} / 123456 (Rol: {area_name})'))
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Usuario {username} ya existe'))

        self.stdout.write(self.style.SUCCESS('\n✅ Usuarios de prueba creados exitosamente!'))
        self.stdout.write(self.style.SUCCESS('\n📋 Credenciales de acceso:'))
        self.stdout.write(self.style.SUCCESS('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━'))
        self.stdout.write(self.style.SUCCESS('👤 ADMINISTRADOR:'))
        self.stdout.write(self.style.SUCCESS('   Usuario: admin'))
        self.stdout.write(self.style.SUCCESS('   Contraseña: admin123'))
        self.stdout.write(self.style.SUCCESS('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━'))
        self.stdout.write(self.style.SUCCESS('👥 DIRECTORES DE ÁREA:'))
        for role_key in areas_roles.keys():
            username = role_key.replace('-', '_')
            self.stdout.write(self.style.SUCCESS(f'   • {areas_roles[role_key]}: {username} / 123456'))
