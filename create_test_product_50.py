#!/usr/bin/env python
"""
Script para crear producto de prueba de $50 según requiere Transbank
Este producto es obligatorio para validar el funcionamiento en producción
"""
import os
import django
import sys

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CreditPackage
from decimal import Decimal

def main():
    print("🧪 CREANDO PRODUCTO DE PRUEBA $50 - REQUISITO TRANSBANK")
    print("=" * 65)
    print("📧 Requerimiento: Transbank solicita producto de $50 para validación")
    print("🎯 Propósito: Realizar transacción de prueba con tarjeta real")
    print("=" * 65)
    
    # Datos del producto de prueba obligatorio
    TEST_PACKAGE_DATA = {
        'name': 'PRUEBA TRANSBANK $50',
        'description': 'Producto de prueba para validación oficial de Transbank',
        'credits_amount': Decimal('50'),  # 50 créditos
        'price_clp': Decimal('50'),       # $50 exactos como requiere Transbank
        'bonus_credits': Decimal('0'),    # Sin bonus para mantener simplicidad
        'is_popular': False,
        'badge_text': 'PRUEBA OFICIAL',
        'color_scheme': 'test',
        'display_order': 0,  # Primer producto en la lista
        'is_active': True
    }
    
    print(f"📦 Datos del producto de prueba:")
    print(f"   • Nombre: {TEST_PACKAGE_DATA['name']}")
    print(f"   • Precio: ${TEST_PACKAGE_DATA['price_clp']}")
    print(f"   • Créditos: {TEST_PACKAGE_DATA['credits_amount']}")
    print(f"   • Badge: {TEST_PACKAGE_DATA['badge_text']}")
    print()
    
    # Verificar si ya existe un producto de $50
    existing_test = CreditPackage.objects.filter(
        price_clp=50
    ).first()
    
    if existing_test:
        print(f"⚠️  Ya existe un producto de $50:")
        print(f"   • ID: {existing_test.id}")
        print(f"   • Nombre: {existing_test.name}")
        print(f"   • Precio: ${existing_test.price_clp}")
        print(f"   • Activo: {existing_test.is_active}")
        
        # Actualizar para asegurar que esté configurado correctamente
        existing_test.name = TEST_PACKAGE_DATA['name']
        existing_test.description = TEST_PACKAGE_DATA['description']
        existing_test.badge_text = TEST_PACKAGE_DATA['badge_text']
        existing_test.display_order = TEST_PACKAGE_DATA['display_order']
        existing_test.is_active = True
        existing_test.save()
        
        print(f"✅ Producto actualizado para prueba de Transbank")
        test_package = existing_test
    else:
        # Crear nuevo producto de prueba
        print("🆕 Creando nuevo producto de prueba...")
        test_package = CreditPackage.objects.create(**TEST_PACKAGE_DATA)
        print(f"✅ Producto de prueba creado con ID: {test_package.id}")
    
    print()
    
    # Verificar todos los productos activos
    all_packages = CreditPackage.objects.filter(is_active=True).order_by('display_order')
    print(f"📋 PRODUCTOS ACTIVOS DISPONIBLES ({all_packages.count()}):")
    
    for i, package in enumerate(all_packages, 1):
        status = "🧪 PRUEBA TRANSBANK" if package.price_clp == 50 else "💰 NORMAL"
        popular = " ⭐ POPULAR" if package.is_popular else ""
        
        print(f"   {i}. {package.name}")
        print(f"      • Precio: ${package.price_clp} - {status}{popular}")
        print(f"      • Créditos: {package.credits_amount} + {package.bonus_credits} bonus")
        print(f"      • Orden: {package.display_order}")
        print()
    
    # Verificar que el producto de $50 esté primero
    first_package = all_packages.first()
    if first_package and first_package.price_clp == 50:
        print("✅ PERFECTO: El producto de $50 aparece PRIMERO en la lista")
    else:
        print("⚠️  ADVERTENCIA: El producto de $50 NO es el primero")
        print("   Recomendación: Debería aparecer primero para facilitar la prueba")
    
    print()
    print("🎯 INSTRUCCIONES PARA LA PRUEBA:")
    print("1. 🌐 Ir a: https://abcpet.co/wallet/purchase/")
    print("2. 🛒 Seleccionar: 'PRUEBA TRANSBANK $50'")
    print("3. 💳 Usar tarjeta REAL (crédito o débito)")
    print("4. ✅ Verificar que la transacción sea exitosa")
    print("5. 📞 Si falla: Contactar soporteweb@transbank.cl")
    print()
    print("🎉 ¡Producto de prueba listo para validación oficial!")
    
    return test_package

if __name__ == "__main__":
    package = main()
    print(f"\n🔗 URL para prueba: https://abcpet.co/wallet/purchase/")
    print(f"📦 Producto ID: {package.id}")
    sys.exit(0)
