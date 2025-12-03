import os
import django
import sys

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.host_registration.models import CotizacionServicio

# Actualizar cotización ID 5 a 'pagada'
try:
    cotizacion = CotizacionServicio.objects.get(id=5)
    print(f"Cotización ID={cotizacion.id}")
    print(f"Estado actual: {cotizacion.estado}")
    print(f"Total: ${cotizacion.total_final}")
    
    cotizacion.estado = 'pagada'
    cotizacion.save()
    
    print(f"✅ Estado actualizado a: {cotizacion.estado}")
except Exception as e:
    print(f"❌ Error: {e}")
