#!/usr/bin/env python3
"""
Script para forzar actualización de configuración Transbank en producción
"""
import os
import sys
import django

# Configurar Django para RENDER
sys.path.append('/opt/render/project/src')  # Path de Render
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig, CreditPackage

def force_update_production_config():
    print("🔧 FORZANDO ACTUALIZACIÓN DE CONFIGURACIÓN EN PRODUCCIÓN")
    print("=" * 60)
    
    # CREDENCIALES OFICIALES CONFIRMADAS POR TRANSBANK (18/08/2025)
    OFFICIAL_COMMERCE_CODE = "597052998672"
    OFFICIAL_API_KEY = "fe41c6f9-0541-452e-8977-81e38d22d051"  # API Key correcta enviada 12/08/25
    
    try:
        # 1. ACTUALIZAR TRANSBANK CONFIG
        deleted_count = TransbankConfig.objects.all().count()
        TransbankConfig.objects.all().delete()
        print(f"✅ Eliminadas {deleted_count} configuración(es) existentes")
        
        # Crear nueva configuración oficial
        config = TransbankConfig.objects.create(
            is_production=True,
            commerce_code=OFFICIAL_COMMERCE_CODE,
            api_key=OFFICIAL_API_KEY
        )
        
        print(f"✅ Configuración OFICIAL creada:")
        print(f"   • ID: {config.id}")
        print(f"   • Código: {config.commerce_code}")
        print(f"   • API Key: {config.api_key[:20]}...")
        print(f"   • Producción: {config.is_production}")
        
        # 2. CREAR PRODUCTO DE PRUEBA $50
        print(f"\n💰 Creando producto de prueba $50...")
        
        test_product, created = CreditPackage.objects.get_or_create(
            name="Test de Prueba",
            defaults={
                'credits_amount': 50,
                'price_clp': 50,
                'description': 'Producto especial para validación Transbank - Producción Oficial',
                'is_active': True,
                'display_order': 0
            }
        )
        
        if not created:
            test_product.credits_amount = 50
            test_product.price_clp = 50
            test_product.description = 'Producto especial para validación Transbank - Producción Oficial'
            test_product.is_active = True
            test_product.display_order = 0
            test_product.save()
        
        print(f"✅ Producto creado: {test_product.name} - ${test_product.price_clp}")
        
        print(f"\n🎯 CONFIGURACIÓN FINAL:")
        print(f"   Commerce Code: {config.commerce_code}")
        print(f"   Test Product: {test_product.name} - ${test_product.price_clp}")
        print(f"   Producción: ACTIVADA ✅")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    success = force_update_production_config()
    if success:
        print("\n🚀 Listo para usar en producción!")
    else:
        print("\n💥 Error al actualizar configuración")
    
    sys.exit(0 if success else 1)
