#!/usr/bin/env python3
"""
🚀 TRIGGER RENDER DEPLOYMENT - FUERZA DEPLOYMENT LIMPIO
====================================================

Este script fuerza un nuevo deployment en Render y actualiza
la configuración de producción con las credenciales oficiales.
"""

import os
import sys
import django
from datetime import datetime

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
sys.path.append('/opt/render/project/src')
django.setup()

def force_production_update():
    """Fuerza actualización de configuración en producción"""
    print("🔧 INICIANDO ACTUALIZACIÓN FORZADA DE PRODUCCIÓN...")
    
    try:
        from abcpet_app.models import TransbankConfig, CreditPackage
        
        # 1. ACTUALIZAR TRANSBANK CON CREDENCIALES OFICIALES
        print("📋 Actualizando credenciales oficiales Transbank...")
        
        config, created = TransbankConfig.objects.get_or_create(
            id=1,
            defaults={
                'commerce_code': '597052998672',
                'api_key': 'df64ac31-0cfa-4c87-bc04-0a4e35d1e3f9',
                'is_production': True,
                'environment': 'PRODUCCION'
            }
        )
        
        # Forzar actualización si ya existe
        if not created:
            config.commerce_code = '597052998672'
            config.api_key = 'df64ac31-0cfa-4c87-bc04-0a4e35d1e3f9'
            config.is_production = True
            config.environment = 'PRODUCCION'
            config.save()
        
        print(f"✅ Config actualizada: {config.commerce_code} - {config.environment}")
        
        # 2. CREAR PRODUCTO DE PRUEBA $50
        print("💰 Creando producto de prueba $50...")
        
        test_product, created = CreditPackage.objects.get_or_create(
            name="Test de Prueba",
            defaults={
                'amount': 50,
                'credits': 50,
                'description': 'Producto especial para validación Transbank - Ambiente de producción'
            }
        )
        
        if not created:
            test_product.amount = 50
            test_product.credits = 50
            test_product.description = 'Producto especial para validación Transbank - Ambiente de producción'
            test_product.save()
        
        print(f"✅ Producto creado: {test_product.name} - ${test_product.amount}")
        
        # 3. VERIFICAR CONFIGURACIÓN
        print("\n📊 CONFIGURACIÓN ACTUAL:")
        print(f"   Commerce Code: {config.commerce_code}")
        print(f"   Environment: {config.environment}")
        print(f"   Production: {config.is_production}")
        print(f"   Test Product: {test_product.name} - ${test_product.amount}")
        
        print(f"\n🎯 DEPLOYMENT TIMESTAMP: {datetime.now()}")
        print("✅ CONFIGURACIÓN ACTUALIZADA EXITOSAMENTE!")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == '__main__':
    success = force_production_update()
    if success:
        print("\n🚀 LISTO PARA DEPLOYMENT!")
        sys.exit(0)
    else:
        print("\n❌ FALLÓ LA ACTUALIZACIÓN")
        sys.exit(1)
