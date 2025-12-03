#!/usr/bin/env python
"""
Script para inicializar la configuración de Transbank
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig

print("🔧 Configurando Transbank...")
print("=" * 70)

# Verificar si ya existe configuración
existing = TransbankConfig.objects.first()

if existing:
    print(f"⚠️  Ya existe una configuración de Transbank:")
    print(f"   Modo: {'PRODUCCIÓN' if existing.is_production else 'TESTING/INTEGRACIÓN'}")
    if existing.commerce_code:
        print(f"   Commerce Code: {existing.commerce_code}")
    else:
        print(f"   Commerce Code: (usando código de integración)")
    print()
    response = input("¿Deseas actualizar la configuración? (si/no): ")
    if response.lower() != 'si':
        print("❌ Operación cancelada.")
        sys.exit(0)
    
    config = existing
    print("✅ Actualizando configuración existente...\n")
else:
    config = TransbankConfig()
    print("✅ Creando nueva configuración...\n")

# Preguntar modo
print("📋 MODO DE OPERACIÓN:")
print("   1. Testing/Integración (por defecto)")
print("   2. Producción")
modo = input("Selecciona modo (1/2) [1]: ").strip() or "1"

if modo == "2":
    config.is_production = True
    print("\n🔴 MODO PRODUCCIÓN ACTIVADO")
    print("   Necesitas ingresar tus credenciales de Transbank:")
    
    commerce_code = input("   Commerce Code: ").strip()
    api_key = input("   API Key: ").strip()
    
    if not commerce_code or not api_key:
        print("❌ Error: Commerce Code y API Key son obligatorios en producción")
        sys.exit(1)
    
    config.commerce_code = commerce_code
    config.api_key = api_key
    
else:
    config.is_production = False
    config.commerce_code = ''
    config.api_key = ''
    print("\n🟢 MODO TESTING/INTEGRACIÓN ACTIVADO")
    print("   Usando credenciales de integración de Transbank:")
    print("   - Commerce Code: 597055555532 (Webpay Plus)")
    print("   - API Key: 579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C")

config.save()

print()
print("=" * 70)
print("✅ Configuración de Transbank guardada exitosamente!")
print()

# Mostrar resumen
print("📊 CONFIGURACIÓN ACTUAL:")
print(f"   Modo: {'🔴 PRODUCCIÓN' if config.is_production else '🟢 TESTING/INTEGRACIÓN'}")
if config.is_production:
    print(f"   Commerce Code: {config.commerce_code}")
    print(f"   API Key: {'*' * (len(config.api_key) - 4)}{config.api_key[-4:] if len(config.api_key) >= 4 else '****'}")
else:
    print(f"   Commerce Code: 597055555532 (integración)")
    print(f"   API Key: 579B532A7440... (integración)")

print()
print("=" * 70)
print("ℹ️  NOTAS:")
print("   - En modo testing, los pagos son simulados")
print("   - En modo producción, se procesan pagos reales")
print("   - Puedes cambiar el modo ejecutando este script nuevamente")
print()
print("✅ ¡Listo para procesar pagos con Webpay Plus!")
