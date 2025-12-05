"""
Script para corregir los precios de solicitudes existentes
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.host_registration.models import SolicitudReserva
from decimal import Decimal

# Obtener todas las solicitudes
solicitudes = SolicitudReserva.objects.all()

print(f"Encontradas {solicitudes.count()} solicitudes")

for solicitud in solicitudes:
    # Calcular el subtotal correcto
    precio_por_noche = solicitud.precio_por_noche or Decimal('28000')
    noches = solicitud.noches or 1
    numero_mascotas = solicitud.numero_mascotas or 1
    
    # Subtotal noches
    subtotal_noches = precio_por_noche * noches * numero_mascotas
    
    # Horas adicionales
    precio_horas = solicitud.precio_horas_adicionales or Decimal('0')
    
    # Subtotal servicio (lo que debe ir en precio_base)
    subtotal_servicio = subtotal_noches + precio_horas
    
    # Total con tarifa ABCPet
    tarifa_servicio = solicitud.tarifa_servicio or Decimal('4990')
    precio_total = subtotal_servicio + tarifa_servicio
    
    # Actualizar si es diferente
    if solicitud.precio_base != subtotal_servicio or solicitud.precio_total != precio_total:
        print(f"\nActualizando solicitud #{solicitud.numero_reserva}")
        print(f"  Precio base: ${solicitud.precio_base} → ${subtotal_servicio}")
        print(f"  Precio total: ${solicitud.precio_total} → ${precio_total}")
        
        solicitud.precio_base = subtotal_servicio
        solicitud.precio_total = precio_total
        solicitud.save()
        print("  ✓ Actualizada")

print("\n¡Proceso completado!")
