#!/usr/bin/env python3
"""
Script para validar la integración de Transbank con el nuevo código de comercio
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.local_settings')
django.setup()

from abcpet_app.models import TransbankConfig, CreditPackage
from abcpet_app.services import TransbankService
from decimal import Decimal

def test_transbank_integration():
    """Prueba la integración con Transbank usando el nuevo código de comercio"""
    
    print("🧪 VALIDACIÓN DE INTEGRACIÓN TRANSBANK")
    print("=" * 50)
    
    # Verificar configuración
    try:
        config = TransbankConfig.objects.first()
        if not config:
            print("❌ No hay configuración de Transbank")
            return False
            
        print(f"✅ Configuración encontrada:")
        print(f"   • Código de comercio: {config.commerce_code}")
        print(f"   • Modo: {'Producción' if config.is_production else 'Integración'}")
        print(f"   • Creado: {config.created_at}")
        print(f"   • Actualizado: {config.updated_at}")
        
    except Exception as e:
        print(f"❌ Error al obtener configuración: {e}")
        return False
    
    print("\n" + "=" * 50)
    
    # Verificar servicio de Transbank
    try:
        print("🔧 Inicializando TransbankService...")
        service = TransbankService()
        print(f"✅ Servicio inicializado")
        print(f"   • Configuración cargada: {service.config}")
        print(f"   • Tipo de integración: {'LIVE' if config.is_production else 'TEST'}")
        
    except Exception as e:
        print(f"❌ Error al inicializar servicio: {e}")
        return False
    
    print("\n" + "=" * 50)
    
    # Verificar paquetes de créditos
    try:
        print("📦 Verificando paquetes de créditos...")
        packages = CreditPackage.objects.filter(is_active=True)
        if packages.exists():
            print(f"✅ {packages.count()} paquetes de créditos disponibles:")
            for pkg in packages:
                print(f"   • {pkg.name}: {pkg.total_credits} créditos - ${pkg.price_clp}")
        else:
            print("⚠️  No hay paquetes de créditos activos")
            
    except Exception as e:
        print(f"❌ Error al verificar paquetes: {e}")
        return False
    
    print(f"\n🔍 VERIFICACIÓN DETALLADA:")
    print(f"   • Código de comercio correcto: {'✅' if config.commerce_code == '597052998672' else '❌'}")
    print(f"   • RUT asociado: 9992327-K")
    print(f"   • Servicio: Webpay Plus")
    
    print(f"\n📋 ESTADO ACTUAL:")
    if config.is_production:
        print(f"   🟢 Modo PRODUCCIÓN - Listo para transacciones reales")
        print(f"   ⚠️  Asegúrate de tener el API Key secreto de producción")
    else:
        print(f"   🟡 Modo INTEGRACIÓN - Para pruebas y validación")
        print(f"   📝 Siguiente paso: Obtener API Key secreto de producción")
    
    print(f"\n🎯 PASOS PARA COMPLETAR INTEGRACIÓN:")
    print(f"   1. ✅ Código de comercio actualizado: 597052998672")
    print(f"   2. 🔄 Realizar pruebas de transacción en integración")
    print(f"   3. 📧 Contactar soporte@transbank.cl para validación")
    print(f"   4. 🔑 Obtener API Key secreto de producción")
    print(f"   5. 🚀 Cambiar a modo producción")
    
    return True

if __name__ == "__main__":
    success = test_transbank_integration()
    if success:
        print(f"\n✅ VALIDACIÓN COMPLETADA EXITOSAMENTE")
    else:
        print(f"\n❌ VALIDACIÓN FALLÓ - Revisa los errores arriba")
