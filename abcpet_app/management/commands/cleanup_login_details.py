from django.core.management.base import BaseCommand
from django.db import transaction
from abcpet_app.models import LoginDetail, CustomUser

class Command(BaseCommand):
    help = 'Limpia registros huérfanos de LoginDetail y datos duplicados'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Muestra qué se eliminaría sin eliminar realmente',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('MODO DRY-RUN: No se eliminarán datos realmente'))
        
        # Buscar registros de LoginDetail huérfanos (usuarios que no existen)
        orphaned_details = LoginDetail.objects.filter(user__isnull=True)
        orphaned_count = orphaned_details.count()
        
        if orphaned_count > 0:
            self.stdout.write(f'Encontrados {orphaned_count} registros huérfanos de LoginDetail')
            if not dry_run:
                with transaction.atomic():
                    orphaned_details.delete()
                self.stdout.write(self.style.SUCCESS(f'Eliminados {orphaned_count} registros huérfanos'))
            else:
                self.stdout.write(f'Se eliminarían {orphaned_count} registros huérfanos')
        else:
            self.stdout.write('No se encontraron registros huérfanos')
        
        # Eliminar registros duplicados (mantener solo el más reciente por usuario)
        from django.db.models import Count, Max
        
        # Encontrar usuarios con múltiples registros de login
        users_with_multiple_logins = LoginDetail.objects.values('user').annotate(
            count=Count('id'),
            latest_timestamp=Max('timestamp')
        ).filter(count__gt=10)  # Solo si tiene más de 10 registros
        
        total_duplicates_removed = 0
        
        for user_data in users_with_multiple_logins:
            user_id = user_data['user']
            count = user_data['count']
            latest_timestamp = user_data['latest_timestamp']
            
            # Obtener los IDs de los registros a mantener (los últimos 5)
            keep_ids = list(LoginDetail.objects.filter(
                user_id=user_id
            ).order_by('-timestamp').values_list('id', flat=True)[:5])
            
            # Eliminar todos los demás registros para este usuario
            old_records = LoginDetail.objects.filter(
                user_id=user_id
            ).exclude(id__in=keep_ids)
            
            old_count = old_records.count()
            
            if old_count > 0:
                self.stdout.write(f'Usuario ID {user_id}: {count} registros total, eliminando {old_count} antiguos')
                total_duplicates_removed += old_count
                
                if not dry_run:
                    old_records.delete()
        
        if total_duplicates_removed > 0:
            if not dry_run:
                self.stdout.write(self.style.SUCCESS(f'Eliminados {total_duplicates_removed} registros antiguos duplicados'))
            else:
                self.stdout.write(f'Se eliminarían {total_duplicates_removed} registros antiguos duplicados')
        else:
            self.stdout.write('No se encontraron registros duplicados excesivos')
        
        # Mostrar estadísticas finales
        total_remaining = LoginDetail.objects.count()
        self.stdout.write(f'Registros de LoginDetail restantes: {total_remaining}')
        
        if not dry_run:
            self.stdout.write(self.style.SUCCESS('Limpieza completada exitosamente'))
        else:
            self.stdout.write(self.style.WARNING('Limpieza en modo DRY-RUN completada'))
