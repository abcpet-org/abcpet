"""
Script para crear reservas de prueba con cotizaciones pagadas
Esto permitirá visualizar el gráfico de reservas por mes
"""
import os
import django
from datetime import datetime, timedelta
from decimal import Decimal
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.utils import timezone
from abcpet_app.models import CustomUser
from abcpet_app.host_registration.models import (
    SolicitudReserva, 
    CotizacionServicio,
    ProgresoRegistroHost
)

def crear_datos_prueba():
    """Crear reservas pagadas de prueba para los últimos 12 meses"""
    
    # Verificar que hay usuarios
    usuarios = list(CustomUser.objects.all()[:10])
    if len(usuarios) < 2:
        print("❌ No hay suficientes usuarios. Crea al menos 2 usuarios primero.")
        return
    
    # Separar clientes y superamigos
    clientes = usuarios[:len(usuarios)//2]
    superamigos = usuarios[len(usuarios)//2:]
    
    print(f"✅ Encontrados {len(clientes)} clientes y {len(superamigos)} superamigos")
    
    # Tipos de servicios
    servicios = ['hospedaje', 'guarderia', 'paseo', 'cuidado_casa', 'visita_domicilio']
    
    hoy = timezone.now()
    total_creadas = 0
    
    # Crear reservas para los últimos 12 meses
    for mes_atras in range(11, -1, -1):
        # Calcular fecha del mes
        mes_fecha = hoy - timedelta(days=30 * mes_atras)
        
        # Número aleatorio de reservas por mes (0-10)
        num_reservas = random.randint(0, 10)
        
        for _ in range(num_reservas):
            try:
                # Seleccionar cliente y superamigo aleatorio
                cliente = random.choice(clientes)
                superamigo = random.choice(superamigos)
                servicio = random.choice(servicios)
                
                # Fecha aleatoria dentro del mes
                dia_random = random.randint(1, 28)
                fecha_reserva = mes_fecha.replace(day=dia_random)
                fecha_inicio = fecha_reserva + timedelta(days=random.randint(1, 10))
                fecha_fin = fecha_inicio + timedelta(days=random.randint(1, 7))
                
                # Precio base
                precio_base = Decimal(random.randint(20000, 100000))
                precio_total = precio_base
                
                # Crear solicitud de reserva
                solicitud = SolicitudReserva.objects.create(
                    cliente=cliente,
                    superamigo=superamigo,
                    servicio_tipo=servicio,
                    fecha_inicio=fecha_inicio.date(),
                    fecha_fin=fecha_fin.date(),
                    fecha_creacion=fecha_reserva,
                    estado='aceptada',
                    mensaje_cliente=f"Reserva de prueba para {servicio}",
                    precio_base=precio_base,
                    precio_upgrades=Decimal('0'),
                    precio_total=precio_total,
                    numero_mascotas=1
                )
                
                # Crear cotización pagada
                noches = random.randint(1, 7)
                precio_por_noche = precio_base / noches
                
                cotizacion = CotizacionServicio.objects.create(
                    solicitud=solicitud,
                    precio_por_noche=precio_por_noche,
                    numero_noches=noches,
                    servicios_adicionales=[],
                    horas_adicionales=0,
                    precio_horas_adicionales=Decimal('0'),
                    descuento_porcentaje=0,
                    descuento_monto=Decimal('0'),
                    tarifa_servicio_porcentaje=Decimal('25.00'),
                    tarifa_administracion=Decimal('4990'),
                    estado='pagada',
                    fecha_respuesta=fecha_reserva,
                    estado_pago_superamigo='pendiente'
                )
                
                total_creadas += 1
                mes_nombre = fecha_reserva.strftime('%B %Y')
                print(f"  ✓ Reserva creada: {servicio} en {mes_nombre} - ${cotizacion.total_final:,.0f}")
                
            except Exception as e:
                print(f"  ✗ Error creando reserva: {e}")
                continue
    
    print(f"\n🎉 Total: {total_creadas} reservas pagadas creadas exitosamente")
    print(f"\n📊 Ahora puedes ver el gráfico en http://127.0.0.1:8000/superadmin/")

if __name__ == '__main__':
    print("=" * 60)
    print("CREANDO RESERVAS DE PRUEBA PARA GRÁFICO")
    print("=" * 60)
    print()
    
    crear_datos_prueba()
