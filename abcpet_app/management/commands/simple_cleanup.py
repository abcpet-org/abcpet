from django.core.management.base import BaseCommand
from django.db import transaction
from abcpet_app.models import LoginDetail

class Command(BaseCommand):
    help = 'Limpia registros excesivos de LoginDetail manteniendo solo los últimos 5 por usuario'

    def handle(self, *args, **options):
        self.stdout.write('Iniciando limpieza de LoginDetail...')
        
        # Obtener todos los usuarios que tienen registros de LoginDetail
        users_with_logins = LoginDetail.objects.values_list('user_id', flat=True).distinct()
        
        total_deleted = 0
        
        for user_id in users_with_logins:
            # Obtener todos los registros para este usuario, ordenados por timestamp
            all_records = LoginDetail.objects.filter(user_id=user_id).order_by('-timestamp')
            total_count = all_records.count()
            
            if total_count > 5:
                # Obtener los IDs de los últimos 5 registros
                keep_ids = list(all_records.values_list('id', flat=True)[:5])
                
                # Eliminar todos los demás
                deleted_count = LoginDetail.objects.filter(
                    user_id=user_id
                ).exclude(id__in=keep_ids).delete()[0]
                
                total_deleted += deleted_count
                self.stdout.write(f'Usuario {user_id}: eliminados {deleted_count} registros (mantenidos 5 de {total_count})')
        
        self.stdout.write(
            self.style.SUCCESS(f'Limpieza completada. Eliminados {total_deleted} registros en total.')
        )
        
        # Mostrar estadísticas finales
        remaining_count = LoginDetail.objects.count()
        self.stdout.write(f'Registros restantes: {remaining_count}')
