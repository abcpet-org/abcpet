#!/usr/bin/env python
"""
Script para crear paquetes de créditos para el sistema de wallet
"""
import os
import sys
import django
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CreditPackage

print("🎁 Creando paquetes de créditos para ABCPet...")
print("=" * 70)

# Verificar si ya existen paquetes
existing_count = CreditPackage.objects.count()
if existing_count > 0:
    print(f"⚠️  Ya existen {existing_count} paquetes. ¿Deseas eliminarlos y crear nuevos?")
    response = input("Escribe 'si' para continuar o Enter para cancelar: ")
    if response.lower() != 'si':
        print("❌ Operación cancelada.")
        sys.exit(0)
    
    print("🗑️  Eliminando paquetes existentes...")
    CreditPackage.objects.all().delete()
    print("✅ Paquetes eliminados\n")

# Definir paquetes de créditos
packages = [
    {
        'name': '🧪 Paquete de Prueba Transbank',
        'description': 'Paquete especial para pruebas con $50',
        'credits_amount': Decimal('1000'),
        'bonus_credits': Decimal('0'),
        'price_clp': Decimal('50'),
        'is_active': True,
        'is_popular': False,
        'display_order': 0,
    },
    {
        'name': '⭐ Paquete Básico',
        'description': 'Perfecto para comenzar',
        'credits_amount': Decimal('5000'),
        'bonus_credits': Decimal('0'),
        'price_clp': Decimal('5000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 1,
    },
    {
        'name': '🔥 Paquete Popular',
        'description': 'El más elegido por nuestros usuarios',
        'credits_amount': Decimal('15000'),
        'bonus_credits': Decimal('2000'),
        'price_clp': Decimal('15000'),
        'is_active': True,
        'is_popular': True,
        'display_order': 2,
    },
    {
        'name': '💎 Paquete Premium',
        'description': 'Máximo valor con bonus extra',
        'credits_amount': Decimal('30000'),
        'bonus_credits': Decimal('5000'),
        'price_clp': Decimal('30000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 3,
    },
    {
        'name': '👑 Paquete Súper Premium',
        'description': 'Para los que quieren lo mejor',
        'credits_amount': Decimal('50000'),
        'bonus_credits': Decimal('10000'),
        'price_clp': Decimal('50000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 4,
    },
    {
        'name': '🚀 Paquete Mega',
        'description': 'El paquete definitivo con mayor ahorro',
        'credits_amount': Decimal('100000'),
        'bonus_credits': Decimal('25000'),
        'price_clp': Decimal('100000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 5,
    },
]

# Crear paquetes
created_count = 0
for pkg_data in packages:
    try:
        package = CreditPackage.objects.create(**pkg_data)
        total_credits = package.credits_amount + package.bonus_credits
        value_per_credit = package.price_clp / total_credits if total_credits > 0 else 0
        
        print(f"✅ {pkg_data['name']}")
        print(f"   💰 Precio: ${pkg_data['price_clp']:,.0f}")
        print(f"   🎯 Créditos base: {pkg_data['credits_amount']:,.0f}")
        if pkg_data['bonus_credits'] > 0:
            print(f"   🎁 Bonus: {pkg_data['bonus_credits']:,.0f}")
        print(f"   📊 Total créditos: {total_credits:,.0f}")
        print(f"   💵 Valor por crédito: ${value_per_credit:.2f}")
        print()
        
        created_count += 1
    except Exception as e:
        print(f"❌ Error creando {pkg_data['name']}: {e}")

print("=" * 70)
print(f"✅ Proceso completado: {created_count} paquetes creados")
print()

# Mostrar resumen
active_packages = CreditPackage.objects.filter(is_active=True).order_by('display_order')
print("📦 PAQUETES ACTIVOS:")
for pkg in active_packages:
    popular_tag = " [MÁS POPULAR]" if pkg.is_popular else ""
    print(f"   {pkg.display_order + 1}. {pkg.name}{popular_tag}")
    print(f"      ${pkg.price_clp:,.0f} → {pkg.total_credits:,.0f} créditos")

print()
print("✅ ¡Listo! Los paquetes ya están disponibles en /wallet/purchase/")
