#!/usr/bin/env python
"""
Script de verificación final para código de comercio Transbank
Verifica que solo el código 597052998672 esté configurado
"""
import os
import django
import sys

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig

def main():
    print("🔍 VERIFICACIÓN FINAL - CÓDIGO DE COMERCIO TRANSBANK")
    print("=" * 60)
    
    # Código correcto
    CORRECT_CODE = "597052998672"
    
    # 1. Verificar configuraciones en base de datos
    configs = TransbankConfig.objects.all()
    print(f"📊 Total configuraciones: {configs.count()}")
    
    all_correct = True
    for config in configs:
        status = "✅ CORRECTO" if config.commerce_code == CORRECT_CODE else "❌ INCORRECTO"
        env = "PRODUCCIÓN" if config.is_production else "INTEGRACIÓN"
        print(f"   • ID: {config.id}")
        print(f"     - Código: {config.commerce_code} - {status}")
        print(f"     - Ambiente: {env}")
        print(f"     - Fecha: {config.updated_at.strftime('%d/%m/%Y %H:%M')}")
        
        if config.commerce_code != CORRECT_CODE:
            all_correct = False
        
        if not config.is_production:
            print(f"     ⚠️  ADVERTENCIA: Configuración no está marcada como producción")
            
    print()
    
    # 2. Verificar que no hay códigos incorrectos
    incorrect_configs = TransbankConfig.objects.exclude(commerce_code=CORRECT_CODE)
    if incorrect_configs.exists():
        print("❌ ERROR: Existen configuraciones con códigos incorrectos:")
        for config in incorrect_configs:
            print(f"   • ID {config.id}: {config.commerce_code}")
        all_correct = False
    else:
        print("✅ Base de datos limpia: No hay códigos incorrectos")
    
    print()
    
    # 3. Verificar configuración de producción
    prod_config = TransbankConfig.objects.filter(
        commerce_code=CORRECT_CODE,
        is_production=True
    ).first()
    
    if prod_config:
        print("✅ Configuración de PRODUCCIÓN encontrada:")
        print(f"   • Código: {prod_config.commerce_code}")
        print(f"   • API Key: {prod_config.api_key[:20]}...")
        print(f"   • Actualizado: {prod_config.updated_at.strftime('%d/%m/%Y %H:%M')}")
    else:
        print("❌ ERROR: No se encontró configuración de producción válida")
        all_correct = False
    
    print()
    print("📋 RESUMEN FINAL:")
    if all_correct and prod_config:
        print("🎉 ¡PERFECTO! Tu infraestructura backend está correctamente configurada:")
        print(f"   ✅ Solo código de producción: {CORRECT_CODE}")
        print(f"   ✅ Ambiente de producción activado")
        print(f"   ✅ Base de datos limpia")
        return True
    else:
        print("⚠️  Se detectaron problemas en la configuración")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
