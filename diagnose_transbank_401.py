#!/usr/bin/env python3
"""
🔍 DIAGNÓSTICO ERROR 401 - TRANSBANK PRODUCCIÓN
===============================================
Este script ayuda a diagnosticar el error "Not Authorized" 
"""
import os
import sys
import django

# Configurar Django para RENDER
sys.path.append('/opt/render/project/src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig
from django.conf import settings

def diagnose_transbank_error():
    print("🔍 DIAGNÓSTICO ERROR 401 - TRANSBANK PRODUCCIÓN")
    print("=" * 60)
    
    try:
        # 1. VERIFICAR CONFIGURACIÓN ACTUAL
        config = TransbankConfig.objects.first()
        print(f"✅ Configuración encontrada:")
        print(f"   • Commerce Code: {config.commerce_code}")
        print(f"   • API Key: {config.api_key[:20]}...")
        print(f"   • Producción: {config.is_production}")
        
        # 2. VERIFICAR DOMINIO
        domain = getattr(settings, 'RENDER_EXTERNAL_HOSTNAME', 'abcpet.co')
        return_url = f"https://{domain}/wallet/payment-return/"
        print(f"\n🌐 URL DE RETORNO:")
        print(f"   • {return_url}")
        
        # 3. VERIFICAR CONFIGURACIÓN RENDER
        print(f"\n⚙️ CONFIGURACIÓN RENDER:")
        print(f"   • RENDER_EXTERNAL_HOSTNAME: {getattr(settings, 'RENDER_EXTERNAL_HOSTNAME', 'NO CONFIGURADO')}")
        
        print(f"\n📞 ACCIÓN REQUERIDA:")
        print(f"   1. CONTACTAR A TRANSBANK inmediatamente")
        print(f"   2. Informar que necesitas REGISTRAR estas URLs:")
        print(f"      - URL de retorno: {return_url}")
        print(f"      - URL de final: https://{domain}/wallet/purchase/")
        print(f"   3. Verificar que tu código {config.commerce_code} esté ACTIVO")
        
        print(f"\n📧 TEMPLATE EMAIL PARA TRANSBANK:")
        print(f"   ---")
        print(f"   Asunto: Registrar URLs para comercio {config.commerce_code}")
        print(f"   ")
        print(f"   Estimados,")
        print(f"   ")
        print(f"   Necesito registrar las siguientes URLs para mi comercio:")
        print(f"   Commerce Code: {config.commerce_code}")
        print(f"   ")
        print(f"   URLs a registrar:")
        print(f"   - URL de retorno: {return_url}")
        print(f"   - URL final: https://{domain}/wallet/purchase/")
        print(f"   - Dominio principal: https://{domain}")
        print(f"   ")
        print(f"   El error actual es: Error 401 - Not Authorized")
        print(f"   ")
        print(f"   Saludos cordiales,")
        print(f"   [Tu nombre]")
        print(f"   ---")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    success = diagnose_transbank_error()
    if success:
        print("\n🎯 PRÓXIMOS PASOS:")
        print("1. Contactar a Transbank AHORA")
        print("2. Registrar las URLs mostradas arriba")
        print("3. Esperar confirmación de activación")
        print("4. Probar de nuevo el pago")
    else:
        print("\n💥 Error en diagnóstico")
    
    sys.exit(0 if success else 1)
