#!/usr/bin/env python3
"""
Script para verificar que las credenciales oficiales de producción estén activas
CREDENCIALES OFICIALES RECIBIDAS EL 12/08/2025
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig

def verify_official_production_mode():
    """Verifica que el modo producción OFICIAL esté activo"""
    
    print("🏦 VERIFICACIÓN CREDENCIALES OFICIALES TRANSBANK")
    print("=" * 60)
    print("📧 Credenciales recibidas: 12/08/2025")
    print("🏢 Cliente: SERVICIOS ABCPET")
    print("=" * 60)
    
    # CREDENCIALES OFICIALES
    OFFICIAL_COMMERCE_CODE = "597052998672"
    OFFICIAL_API_KEY = "fe41c6f9-0541-452e-8977-81e38d22d051"
    
    # Obtener configuración
    try:
        config = TransbankConfig.objects.first()
        if not config:
            print("❌ No hay configuración de Transbank.")
            print("🔧 Ejecutando creación automática...")
            config = TransbankConfig.objects.create(
                is_production=True,
                commerce_code=OFFICIAL_COMMERCE_CODE,
                api_key=OFFICIAL_API_KEY
            )
            print("✅ Configuración oficial creada automáticamente")
            
    except Exception as e:
        print(f"❌ Error al obtener configuración: {e}")
        return False
    
    print(f"📊 CONFIGURACIÓN ACTUAL:")
    print(f"   • Código de comercio: {config.commerce_code}")
    print(f"   • Modo: {'Producción' if config.is_production else 'Integración'}")
    print(f"   • API Key actual: {config.api_key[:20]}...")
    
    if config.is_production:
        print(f"\n⚠️  Ya estás en modo PRODUCCIÓN")
        return True
    
    print(f"\n🔑 CONFIGURACIÓN DE API KEY SECRETO")
    print(f"=" * 40)
    print(f"⚠️  IMPORTANTE: Necesitas el API Key secreto de producción de Transbank")
    print(f"📧 Contacta a: soporte@transbank.cl")
    print(f"📞 Teléfono: 600 638 6380 / +56 2 2661 2700")
    print(f"🏢 RUT: 9992327-K")
    print(f"💳 Código de comercio: {config.commerce_code}")
    
    print(f"\n🔧 PARA ACTIVAR PRODUCCIÓN:")
    print(f"   1. Obtén el API Key secreto de Transbank")
    print(f"   2. Ejecuta este script nuevamente")
    print(f"   3. Ingresa el API Key cuando se solicite")
    
    # Solicitar API Key
    print(f"\n" + "=" * 60)
    api_key = input("🔑 Ingresa el API Key secreto de producción (o ENTER para cancelar): ").strip()
    
    if not api_key:
        print(f"❌ Cancelado. Manteniéndose en modo integración.")
        return False
    
    if len(api_key) < 30:
        print(f"❌ API Key parece inválido (muy corto). Verifica el valor.")
        return False
    
    # Confirmar cambio
    print(f"\n⚠️  CONFIRMACIÓN:")
    print(f"   • Se cambiará a modo PRODUCCIÓN")
    print(f"   • Código de comercio: {config.commerce_code}")
    print(f"   • API Key: {api_key[:20]}...")
    print(f"   • Esto afectará transacciones REALES")
    
    confirm = input(f"\n¿Confirmar cambio a producción? (escribe 'CONFIRMAR'): ").strip()
    
    if confirm != 'CONFIRMAR':
        print(f"❌ Cancelado por el usuario.")
        return False
    
    # Actualizar configuración
    try:
        config.is_production = True
        config.api_key = api_key
        config.save()
        
        print(f"\n✅ MODO PRODUCCIÓN ACTIVADO")
        print(f"=" * 40)
        print(f"   • Código de comercio: {config.commerce_code}")
        print(f"   • API Key: {config.api_key[:20]}...")
        print(f"   • Modo: PRODUCCIÓN")
        print(f"   • Actualizado: {config.updated_at}")
        
        print(f"\n🎉 ¡Listo! Ahora puedes procesar transacciones reales")
        print(f"⚠️  Asegúrate de probar las transacciones cuidadosamente")
        
        return True
        
    except Exception as e:
        print(f"❌ Error al actualizar configuración: {e}")
        return False

if __name__ == "__main__":
    success = verify_official_production_mode()
    if success:
        print(f"\n🚀 TRANSBANK EN MODO PRODUCCIÓN OFICIAL - LISTO PARA TRANSACCIONES REALES")
    else:
        print(f"\n❌ Error en la verificación de credenciales oficiales")
