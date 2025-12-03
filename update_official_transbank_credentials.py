#!/usr/bin/env python
"""
Script para actualizar a credenciales oficiales de producción TRANSBANK
Credenciales recibidas el 12/08/2025 para SERVICIOS ABCPET
CÓDIGO OFICIAL: 597052998672
API KEY OFICIAL: fe41c6f9-0541-452e-8977-81e38d22d051
"""
import os
import django
import sys

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig

def main():
    print("🏦 ACTUALIZACIÓN A CREDENCIALES OFICIALES TRANSBANK")
    print("=" * 70)
    print("📧 Credenciales recibidas: 12/08/2025 - SERVICIOS ABCPET")
    print("🚀 Estado: PRODUCCIÓN OFICIAL ACTIVADA")
    print("=" * 70)
    
    # CREDENCIALES OFICIALES DE PRODUCCIÓN
    OFFICIAL_COMMERCE_CODE = "597052998672"
    OFFICIAL_API_KEY = "fe41c6f9-0541-452e-8977-81e38d22d051"
    
    # CREDENCIALES OBSOLETAS A ELIMINAR
    OBSOLETE_API_KEYS = [
        "579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C"  # API Key de testing
    ]
    
    print(f"✅ Código de Comercio OFICIAL: {OFFICIAL_COMMERCE_CODE}")
    print(f"✅ API Key OFICIAL: {OFFICIAL_API_KEY}")
    print(f"❌ API Keys OBSOLETAS a eliminar: {len(OBSOLETE_API_KEYS)}")
    print()
    
    # 1. Revisar configuraciones existentes
    configs = TransbankConfig.objects.all()
    print(f"📋 Configuraciones encontradas: {configs.count()}")
    
    for config in configs:
        print(f"   - ID: {config.id}")
        print(f"     • Código: {config.commerce_code}")
        print(f"     • API Key: {config.api_key[:20]}...")
        print(f"     • Producción: {config.is_production}")
        print()
    
    # 2. Eliminar TODAS las configuraciones obsoletas
    print("🗑️  ELIMINANDO configuraciones obsoletas...")
    deleted_count = TransbankConfig.objects.all().count()
    TransbankConfig.objects.all().delete()
    print(f"✅ Eliminadas {deleted_count} configuración(es) obsoletas")
    print()
    
    # 3. Crear configuración OFICIAL de producción
    print("🆕 CREANDO configuración OFICIAL de producción...")
    official_config = TransbankConfig.objects.create(
        is_production=True,
        commerce_code=OFFICIAL_COMMERCE_CODE,
        api_key=OFFICIAL_API_KEY
    )
    
    print(f"✅ Configuración OFICIAL creada:")
    print(f"   • ID: {official_config.id}")
    print(f"   • Código de Comercio: {official_config.commerce_code}")
    print(f"   • API Key: {official_config.api_key[:20]}...")
    print(f"   • Ambiente: {'PRODUCCIÓN OFICIAL' if official_config.is_production else 'INTEGRACIÓN'}")
    print(f"   • Fecha de creación: {official_config.created_at.strftime('%d/%m/%Y %H:%M:%S')}")
    print()
    
    # 4. Verificación final
    final_configs = TransbankConfig.objects.all()
    print("🎯 VERIFICACIÓN FINAL:")
    print(f"   • Total configuraciones: {final_configs.count()}")
    
    for config in final_configs:
        api_key_status = "✅ OFICIAL" if config.api_key == OFFICIAL_API_KEY else "❌ OBSOLETA"
        code_status = "✅ OFICIAL" if config.commerce_code == OFFICIAL_COMMERCE_CODE else "❌ OBSOLETO"
        env_status = "✅ PRODUCCIÓN" if config.is_production else "❌ INTEGRACIÓN"
        
        print(f"   - Configuración ID {config.id}:")
        print(f"     • Código: {config.commerce_code} - {code_status}")
        print(f"     • API Key: {config.api_key[:20]}... - {api_key_status}")
        print(f"     • Ambiente: {env_status}")
    
    print()
    
    # 5. Verificar que solo están las credenciales oficiales
    incorrect_configs = TransbankConfig.objects.exclude(
        commerce_code=OFFICIAL_COMMERCE_CODE,
        api_key=OFFICIAL_API_KEY
    )
    
    if incorrect_configs.exists():
        print("❌ ERROR: Existen configuraciones incorrectas")
        for config in incorrect_configs:
            print(f"   • ID {config.id}: {config.commerce_code} / {config.api_key[:20]}...")
        return False
    else:
        print("✅ PERFECTO: Solo credenciales oficiales en el sistema")
    
    print()
    print("🎉 ACTUALIZACIÓN COMPLETADA EXITOSAMENTE")
    print("=" * 70)
    print("📊 RESUMEN FINAL:")
    print(f"   ✅ Código de Comercio: {OFFICIAL_COMMERCE_CODE}")
    print(f"   ✅ API Key: {OFFICIAL_API_KEY[:20]}...")
    print(f"   ✅ Ambiente: PRODUCCIÓN OFICIAL")
    print(f"   ✅ Estado: LISTO PARA TRANSACCIONES REALES")
    print()
    print("🚀 PRÓXIMOS PASOS REQUERIDOS:")
    print("   1. Realizar transacción de prueba con $50")
    print("   2. Usar tarjeta real (crédito o débito)")
    print("   3. Validar funcionamiento correcto")
    print("   4. Si funciona: ¡Sistema en producción!")
    print("   5. Si falla: Contactar soporteweb@transbank.cl")
    print()
    print("📞 SOPORTE TRANSBANK:")
    print("   • Teléfono: 600 638 6380")
    print("   • Celular: +562 2661 2700")
    print("   • Email: soporteweb@transbank.cl")
    print("=" * 70)
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
