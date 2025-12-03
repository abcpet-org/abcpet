#!/usr/bin/env python
"""
Script para crear 3 paquetes simples de recarga sin bonus
"""
import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CreditPackage

def create_simple_packages():
    """Crear 3 paquetes simples sin bonus"""
    
    print("💵 Creando paquetes simples de RECARGA...")
    
    # Eliminar todos los paquetes antiguos
    old_count = CreditPackage.objects.all().count()
    CreditPackage.objects.all().delete()
    print(f"🗑️  Eliminando {old_count} paquetes antiguos...")
    
    # Crear 3 paquetes nuevos (sin bonus, 1:1)
    packages = [
        {
            'name': 'Recarga $50.000',
            'price_clp': 50000,
            'credits_amount': 50000,
            'bonus_credits': 0,
            'is_popular': False,
            'is_active': True,
        },
        {
            'name': 'Recarga $75.000',
            'price_clp': 75000,
            'credits_amount': 75000,
            'bonus_credits': 0,
            'is_popular': True,  # Más popular
            'is_active': True,
        },
        {
            'name': 'Recarga $200.000',
            'price_clp': 200000,
            'credits_amount': 200000,
            'bonus_credits': 0,
            'is_popular': False,
            'is_active': True,
        },
    ]
    
    for pkg_data in packages:
        package = CreditPackage.objects.create(**pkg_data)
        popular = " [MÁS POPULAR]" if package.is_popular else ""
        print(f"✅ {package.name}: Pagas ${package.price_clp:,} → Recibes ${package.total_credits:,}{popular}")
    
    print(f"\n✅ Proceso completado: {len(packages)} paquetes creados")
    print("📌 Todos los paquetes son 1:1 (sin bonus)")

if __name__ == '__main__':
    create_simple_packages()
