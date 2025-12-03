#!/usr/bin/env python3
"""
🔍 DIAGNÓSTICO COMPLETO - LOCAL vs RENDER
========================================
Comparar configuración entre local y Render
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

def full_diagnosis():
    print("🔍 DIAGNÓSTICO COMPLETO - LOCAL vs RENDER")
    print("=" * 60)
    
    try:
        # 1. CONFIGURACIÓN TRANSBANK
        config = TransbankConfig.objects.first()
        print(f"✅ TRANSBANK CONFIG:")
        print(f"   • Commerce Code: {config.commerce_code}")
        print(f"   • API Key: {config.api_key[:20]}...")
        print(f"   • Producción: {config.is_production}")
        
        # 2. VARIABLES DE ENTORNO CRÍTICAS
        print(f"\n🌍 VARIABLES DE ENTORNO:")
        print(f"   • RENDER_EXTERNAL_HOSTNAME: {os.environ.get('RENDER_EXTERNAL_HOSTNAME', 'NO CONFIGURADO')}")
        print(f"   • DEBUG: {os.environ.get('DEBUG', 'NO CONFIGURADO')}")
        print(f"   • SECRET_KEY configurado: {'✅' if os.environ.get('SECRET_KEY') else '❌'}")
        
        # 3. CONFIGURACIÓN DJANGO
        print(f"\n⚙️ DJANGO SETTINGS:")
        print(f"   • ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
        print(f"   • SITE_URL: {getattr(settings, 'SITE_URL', 'NO CONFIGURADO')}")
        print(f"   • SITE_DOMAIN: {getattr(settings, 'SITE_DOMAIN', 'NO CONFIGURADO')}")
        
        # 4. URL DE RETORNO CALCULADA
        from abcpet_app.services import TransbankService
        service = TransbankService()
        return_url = service.get_return_url()
        print(f"\n🔗 URL DE RETORNO:")
        print(f"   • {return_url}")
        
        # 5. PROBLEMA IDENTIFICADO
        print(f"\n🚨 PROBLEMA IDENTIFICADO:")
        render_hostname = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
        
        if render_hostname and 'onrender.com' in render_hostname:
            print(f"   ❌ PROBLEMA: Usando {render_hostname}")
            print(f"   ✅ SOLUCIÓN: Debe usar abcpet.co")
            print(f"")
            print(f"   🔧 ACCIÓN REQUERIDA:")
            print(f"   1. En Render dashboard, ir a Environment Variables")
            print(f"   2. CAMBIAR RENDER_EXTERNAL_HOSTNAME de:")
            print(f"      '{render_hostname}'")
            print(f"      A:")
            print(f"      'abcpet.co'")
            print(f"   3. Hacer redeploy")
        elif render_hostname == 'abcpet.co':
            print(f"   ✅ RENDER_EXTERNAL_HOSTNAME está correcto: {render_hostname}")
            print(f"   🔍 VERIFICAR: Las URLs pueden estar bien configuradas")
            print(f"   💡 POSIBLE CAUSA: Transbank aún no ha registrado las URLs")
        else:
            print(f"   ❓ RENDER_EXTERNAL_HOSTNAME: {render_hostname}")
            print(f"   🔧 ESTABLECER EN: 'abcpet.co'")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    success = full_diagnosis()
    if success:
        print(f"\n🎯 SIGUIENTES PASOS:")
        print(f"1. Verificar/corregir RENDER_EXTERNAL_HOSTNAME")
        print(f"2. Redeploy si es necesario")
        print(f"3. Contactar a Transbank con URLs correctas")
    else:
        print(f"\n💥 Error en diagnóstico")
    
    sys.exit(0 if success else 1)
