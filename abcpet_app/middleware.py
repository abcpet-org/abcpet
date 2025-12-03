from .models import LoginDetail
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
import logging

logger = logging.getLogger(__name__)

class LoginDetailMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Solo registrar detalles de login cuando sea realmente necesario
        # Evitar crear registros innecesarios que causan problemas de integridad
        if (request.user.is_authenticated and 
            request.method == 'POST' and 
            request.path in ['/login/', '/admin/login/'] and
            response.status_code == 302):  # Solo en redirects exitosos después del login
            
            try:
                # Verificar si ya existe un registro muy reciente (últimos 30 minutos)
                from django.utils import timezone
                from datetime import timedelta
                
                recent_login = LoginDetail.objects.filter(
                    user=request.user,
                    timestamp__gte=timezone.now() - timedelta(minutes=30)
                ).exists()
                
                if not recent_login:
                    # Crear el registro de login
                    LoginDetail.objects.create(
                        user=request.user,
                        ip_address=request.META.get('REMOTE_ADDR', '127.0.0.1'),
                        user_agent=request.META.get('HTTP_USER_AGENT', 'Unknown')[:500]  # Limitar longitud
                    )
                    
                    # Mantener solo los últimos 10 registros por usuario para evitar acumulación
                    user_logins = LoginDetail.objects.filter(user=request.user).order_by('-timestamp')
                    if user_logins.count() > 10:
                        # Eliminar los más antiguos
                        old_login_ids = list(user_logins.values_list('id', flat=True)[10:])
                        if old_login_ids:
                            LoginDetail.objects.filter(id__in=old_login_ids).delete()
                            
            except IntegrityError as e:
                logger.error(f"Error al crear LoginDetail para usuario {request.user.id}: {e}")
            except Exception as e:
                logger.error(f"Error inesperado en LoginDetailMiddleware: {e}")

        return response
    
class AdminRoleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/administrador/') and not request.path.startswith('/administrador/login/'):
            if not request.user.is_authenticated:
                return redirect('/administrador/login/')
            if not request.user.is_staff:
                raise PermissionDenied("No tienes permiso para acceder a esta página.")
        response = self.get_response(request)
        return response