#!/usr/bin/env python
"""
Script para corregir el código de comercio de Transbank en todo el sistema
Elimina códigos incorrectos y asegura que solo se use el código 597052998672
"""
import os
import django
import sys

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig

def main():
    print("🔧 CORRECCIÓN DE CÓDIGO DE COMERCIO TRANSBANK")
    print("=" * 60)
    
    # Código correcto que debe usarse
    CORRECT_CODE = "597052998672"
    INCORRECT_CODES = ["597055555532"]  # Códigos incorrectos a eliminar
    
    print(f"✅ Código CORRECTO: {CORRECT_CODE}")
    print(f"❌ Códigos INCORRECTOS a eliminar: {', '.join(INCORRECT_CODES)}")
    print()
    
    # 1. Revisar configuraciones existentes
    configs = TransbankConfig.objects.all()
    print(f"📋 Configuraciones encontradas: {configs.count()}")
    
    for config in configs:
        print(f"   - ID: {config.id}, Código: {config.commerce_code}, Producción: {config.is_production}")
    
    print()
    
    # 2. Eliminar configuraciones con códigos incorrectos
    deleted_count = 0
    for incorrect_code in INCORRECT_CODES:
        incorrect_configs = TransbankConfig.objects.filter(commerce_code=incorrect_code)
        count = incorrect_configs.count()
        if count > 0:
            print(f"🗑️  Eliminando {count} configuración(es) con código incorrecto: {incorrect_code}")
            incorrect_configs.delete()
            deleted_count += count
    
    # 3. Asegurar que existe una configuración correcta
    correct_config, created = TransbankConfig.objects.get_or_create(
        commerce_code=CORRECT_CODE,
        defaults={
            'is_production': True,  # Configurar como producción
            'api_key': '579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C'
        }
    )
    
    if created:
        print(f"✅ Configuración correcta creada con código: {CORRECT_CODE}")
    else:
        # Actualizar a producción si no lo estaba
        if not correct_config.is_production:
            correct_config.is_production = True
            correct_config.save()
            print(f"✅ Configuración actualizada a producción: {CORRECT_CODE}")
        else:
            print(f"✅ Configuración correcta ya existía: {CORRECT_CODE}")
    
    print()
    print("📊 RESUMEN:")
    print(f"   • Configuraciones eliminadas: {deleted_count}")
    print(f"   • Configuración correcta: {CORRECT_CODE} ({'creada' if created else 'ya existía'})")
    
    # 4. Verificación final
    final_configs = TransbankConfig.objects.all()
    print(f"   • Total configuraciones finales: {final_configs.count()}")
    
    print()
    print("🎯 VERIFICACIÓN FINAL:")
    for config in final_configs:
        status = "✅ CORRECTO" if config.commerce_code == CORRECT_CODE else "❌ INCORRECTO"
        env = "PRODUCCIÓN" if config.is_production else "INTEGRACIÓN"
        print(f"   - Código: {config.commerce_code} - {env} - {status}")
    
    # 5. Verificar si solo queda el código correcto
    incorrect_remaining = TransbankConfig.objects.exclude(commerce_code=CORRECT_CODE)
    if incorrect_remaining.exists():
        print("⚠️  ADVERTENCIA: Aún existen configuraciones con códigos incorrectos")
        return False
    else:
        print("🎉 ¡ÉXITO! Solo el código correcto está configurado en el sistema")
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
