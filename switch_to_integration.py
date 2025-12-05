#!/usr/bin/env python
"""
Script para cambiar Transbank a modo INTEGRACIÓN/TESTING
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig

print("🔧 Cambiando Transbank a modo INTEGRACIÓN")
print("=" * 70)

# Obtener o crear configuración
config, created = TransbankConfig.objects.get_or_create(
    defaults={
        'is_production': False,
        'commerce_code': '597055555532',  # Código de integración
        'api_key': '579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C'  # API Key de integración
    }
)

if not created:
    # Actualizar configuración existente
    config.is_production = False
    config.commerce_code = '597055555532'  # Código de integración
    config.api_key = '579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C'
    config.save()
    print("✅ Configuración actualizada")
else:
    print("✅ Configuración creada")

print("\n📋 CONFIGURACIÓN ACTUAL:")
print(f"   • Modo: {'PRODUCCIÓN' if config.is_production else 'INTEGRACIÓN/TESTING'}")
print(f"   • Código de comercio: {config.commerce_code}")
print(f"   • API Key: {config.api_key[:20]}...")
print("\n✅ Transbank configurado en modo INTEGRACIÓN")
print("\n🧪 TARJETAS DE PRUEBA:")
print("   • Tarjeta Redcompra: 4051885600446623")
print("   • RUT: 11.111.111-1")
print("   • Clave: 123")
print("\n   • Tarjeta de Crédito: 4051885600446623")
print("   • CVV: 123")
print("   • Fecha: Cualquier fecha futura")
print("\n⚠️  IMPORTANTE: Reinicia el servidor Django para aplicar los cambios")
print("=" * 70)
