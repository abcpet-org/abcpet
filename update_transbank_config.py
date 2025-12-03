#!/usr/bin/env python3
"""
Script para actualizar la configuración de Transbank con el nuevo código de comercio de producción
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.local_settings')
django.setup()

from abcpet_app.models import TransbankConfig

def update_transbank_config():
    """Actualiza la configuración de Transbank con el código de comercio de producción"""
    
    print("🔧 ACTUALIZANDO CONFIGURACIÓN DE TRANSBANK")
    print("=" * 50)
    print(f"📋 Nuevo código de comercio: 597052998672")
    print(f"🏢 RUT empresa: 9992327-K")
    print(f"🛡️  Servicio: Webpay Plus")
    print("=" * 50)
    
    # Obtener o crear configuración
    config, created = TransbankConfig.objects.get_or_create(
        defaults={
            'is_production': False,  # Mantener en modo integración hasta tener API Key secreto
            'commerce_code': '597052998672',
            'api_key': '579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C'  # Integración
        }
    )
    
    if not created:
        # Actualizar configuración existente
        config.commerce_code = '597052998672'
        config.save()
        print("✅ Configuración existente actualizada")
    else:
        print("✅ Nueva configuración creada")
    
    print(f"\n📊 CONFIGURACIÓN ACTUAL:")
    print(f"   • Código de comercio: {config.commerce_code}")
    print(f"   • Modo: {'Producción' if config.is_production else 'Integración'}")
    print(f"   • API Key: {config.api_key[:20]}...")
    
    print(f"\n⚠️  PASOS SIGUIENTES:")
    print(f"   1. Realizar integración y validación con código: {config.commerce_code}")
    print(f"   2. Contactar soporte@transbank.cl para obtener API Key secreto")
    print(f"   3. Actualizar is_production=True cuando tengas API Key de producción")
    print(f"   4. Probar transacciones en ambiente de integración")
    
    print(f"\n🔗 DOCUMENTACIÓN:")
    print(f"   https://www.transbankdevelopers.cl/documentacion/como_empezar#proceso-tecnico-de-integracion")
    
    return config

if __name__ == "__main__":
    update_transbank_config()
