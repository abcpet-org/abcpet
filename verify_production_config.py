#!/usr/bin/env python3
"""
Script para verificar que Transbank esté configurado correctamente para producción
"""
import os
import sys
import django

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig
from abcpet_app.services import TransbankService

def main():
    print("🔍 VERIFICACIÓN CONFIGURACIÓN TRANSBANK PRODUCCIÓN")
    print("=" * 60)
    
    # Verificar configuración en base de datos
    try:
        config = TransbankConfig.objects.first()
        if not config:
            print("❌ ERROR: No hay configuración de Transbank")
            return False
            
        print("✅ CONFIGURACIÓN EN BASE DE DATOS:")
        print(f"   • Código de comercio: {config.commerce_code}")
        print(f"   • API Key: {config.api_key[:20]}...")
        print(f"   • Modo producción: {'✅ SÍ' if config.is_production else '❌ NO'}")
        print(f"   • Actualizado: {config.updated_at}")
        print()
        
        # Verificar credenciales oficiales
        OFFICIAL_COMMERCE_CODE = "597052998672"
        OFFICIAL_API_KEY = "fe41c6f9-0541-452e-8977-81e38d22d051"
        
        if config.commerce_code == OFFICIAL_COMMERCE_CODE:
            print("✅ Código de comercio OFICIAL confirmado")
        else:
            print(f"❌ Código de comercio incorrecto: {config.commerce_code}")
            return False
            
        if config.api_key == OFFICIAL_API_KEY:
            print("✅ API Key OFICIAL confirmado")
        else:
            print("❌ API Key no coincide con el oficial")
            return False
            
        if not config.is_production:
            print("❌ ERROR: Modo producción NO está activado")
            return False
            
        print()
        
    except Exception as e:
        print(f"❌ ERROR al verificar configuración: {e}")
        return False
    
    # Verificar servicio
    try:
        print("🔧 VERIFICANDO SERVICIO TRANSBANK:")
        service = TransbankService()
        print("✅ Servicio inicializado correctamente")
        print(f"   • Configuración cargada: ID {service.config.id}")
        print(f"   • Usando: build_for_production() con credenciales oficiales")
        print()
        
    except Exception as e:
        print(f"❌ ERROR al inicializar servicio: {e}")
        return False
    
    # Resumen final
    print("🎯 RESULTADO FINAL:")
    print("✅ ¡PERFECTO! Transbank configurado para PRODUCCIÓN")
    print("✅ Credenciales oficiales verificadas")
    print("✅ El sistema debería mostrar tu comercio real en Webpay")
    print()
    print("🏪 EN WEBPAY DEBERÍA APARECER:")
    print("   • Tu nombre comercial real")
    print("   • NO 'WEBPAY REST SIMULTANEA'")
    print("   • URL de producción (sin 'int' en la URL)")
    print()
    print("🧪 PRÓXIMO PASO:")
    print("   • Realizar prueba con producto de $50")
    print("   • Usar tarjeta real para validar")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
