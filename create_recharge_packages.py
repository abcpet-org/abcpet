#!/usr/bin/env python
"""
Script para crear paquetes de RECARGA DE SALDO (no créditos)
El usuario recarga $X y tiene $X disponible para pagar
"""
import os
import sys
import django
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CreditPackage

print("💵 Creando paquetes de RECARGA DE SALDO para ABCPet...")
print("=" * 70)
print("Nota: Ahora el saldo es 1:1 con pesos chilenos")
print("     Si recargas $10,000 → tendrás $10,000 en tu wallet")
print("=" * 70)
print()

# Eliminar paquetes existentes
existing_count = CreditPackage.objects.count()
if existing_count > 0:
    print(f"🗑️  Eliminando {existing_count} paquetes de créditos antiguos...")
    CreditPackage.objects.all().delete()
    print("✅ Paquetes eliminados\n")

# Definir paquetes de RECARGA
# credits_amount = el monto que se recarga
# bonus_credits = bonus adicional (opcional)
# price_clp = lo que paga el usuario

packages = [
    {
        'name': '🧪 Prueba Transbank',
        'description': 'Recarga de prueba con $50',
        'credits_amount': Decimal('50'),  # Recarga $50
        'bonus_credits': Decimal('0'),     # Sin bonus
        'price_clp': Decimal('50'),        # Paga $50
        'is_active': True,
        'is_popular': False,
        'display_order': 0,
    },
    {
        'name': '💵 Recarga $5.000',
        'description': 'Recarga básica',
        'credits_amount': Decimal('5000'),
        'bonus_credits': Decimal('0'),
        'price_clp': Decimal('5000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 1,
    },
    {
        'name': '💰 Recarga $10.000',
        'description': 'Recarga recomendada',
        'credits_amount': Decimal('10000'),
        'bonus_credits': Decimal('1000'),  # +$1.000 bonus
        'price_clp': Decimal('10000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 2,
    },
    {
        'name': '🔥 Recarga $20.000',
        'description': 'La más elegida - Incluye bonus',
        'credits_amount': Decimal('20000'),
        'bonus_credits': Decimal('2500'),  # +$2.500 bonus
        'price_clp': Decimal('20000'),
        'is_active': True,
        'is_popular': True,  # Más popular
        'display_order': 3,
    },
    {
        'name': '💎 Recarga $50.000',
        'description': 'Mayor valor con bonus especial',
        'credits_amount': Decimal('50000'),
        'bonus_credits': Decimal('7500'),  # +$7.500 bonus
        'price_clp': Decimal('50000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 4,
    },
    {
        'name': '👑 Recarga $100.000',
        'description': 'Máximo ahorro con bonus premium',
        'credits_amount': Decimal('100000'),
        'bonus_credits': Decimal('20000'),  # +$20.000 bonus
        'price_clp': Decimal('100000'),
        'is_active': True,
        'is_popular': False,
        'display_order': 5,
    },
]

# Crear paquetes
created_count = 0
print("📦 CREANDO PAQUETES DE RECARGA:\n")

for pkg_data in packages:
    try:
        package = CreditPackage.objects.create(**pkg_data)
        total_saldo = package.credits_amount + package.bonus_credits
        
        print(f"✅ {pkg_data['name']}")
        print(f"   💳 Pagas: ${pkg_data['price_clp']:,.0f}")
        print(f"   💵 Recibes: ${pkg_data['credits_amount']:,.0f}")
        if pkg_data['bonus_credits'] > 0:
            print(f"   🎁 Bonus: +${pkg_data['bonus_credits']:,.0f}")
            print(f"   ✨ TOTAL EN TU WALLET: ${total_saldo:,.0f}")
            savings = (pkg_data['bonus_credits'] / pkg_data['price_clp'] * 100)
            print(f"   📈 Ahorras: {savings:.1f}%")
        else:
            print(f"   💰 Saldo final: ${total_saldo:,.0f}")
        print()
        
        created_count += 1
    except Exception as e:
        print(f"❌ Error creando {pkg_data['name']}: {e}")

print("=" * 70)
print(f"✅ Proceso completado: {created_count} paquetes de recarga creados")
print()

# Mostrar resumen
active_packages = CreditPackage.objects.filter(is_active=True).order_by('display_order')
print("📊 RESUMEN DE PAQUETES ACTIVOS:")
print()
for pkg in active_packages:
    popular_tag = " 🔥 [MÁS POPULAR]" if pkg.is_popular else ""
    total = pkg.total_credits
    print(f"   {pkg.display_order + 1}. {pkg.name}{popular_tag}")
    print(f"      💳 Pagas ${pkg.price_clp:,.0f} → 💰 Obtienes ${total:,.0f} en tu wallet")
    if pkg.bonus_credits > 0:
        print(f"      🎁 Incluye ${pkg.bonus_credits:,.0f} de bonus")
    print()

print("=" * 70)
print("✅ ¡Listo! Ahora el sistema funciona con SALDO EN PESOS ($)")
print("   - Pagas $X → Obtienes $X en tu wallet (+ bonus opcional)")
print("   - Usas tu saldo para pagar reservas")
print("   - Todo en pesos chilenos, sin conversión de créditos")
