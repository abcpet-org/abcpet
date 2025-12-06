#!/usr/bin/env python
"""
Script para crear código promocional josemiguell con 100% descuento
"""
import os
import sys
import django
from datetime import datetime, timedelta

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import PromoCode
from django.utils import timezone

def create_josemiguell_promo():
    """Crear código promocional josemiguell con 100% de descuento"""
    
    code = "josemiguell"
    
    # Verificar si ya existe
    if PromoCode.objects.filter(code=code).exists():
        print(f"❌ Código promocional '{code}' ya existe")
        promo = PromoCode.objects.get(code=code)
        print(f"   - Descripción: {promo.description}")
        print(f"   - Descuento: {promo.discount_value}%")
        print(f"   - Válido hasta: {promo.valid_until}")
        print(f"   - Activo: {promo.is_active}")
        print(f"   - Usos: {promo.usage_count}/{promo.usage_limit or '∞'}")
        return
    
    # Crear código promocional
    try:
        now = timezone.now()
        valid_until = now + timedelta(days=365)  # Válido por 1 año
        
        promo = PromoCode.objects.create(
            code=code,
            description="Código promocional especial josemiguell - 100% descuento",
            discount_type='percentage',
            discount_value=100.00,  # 100% de descuento
            min_purchase_amount=0,  # Sin mínimo de compra
            max_discount_amount=None,  # Sin límite de descuento
            usage_limit=None,  # Usos ilimitados
            usage_count=0,
            valid_from=now,
            valid_until=valid_until,
            is_active=True
        )
        
        print(f"✅ Código promocional creado exitosamente:")
        print(f"   - Código: {promo.code}")
        print(f"   - Descuento: {promo.discount_value}% (100% GRATIS)")
        print(f"   - Válido desde: {promo.valid_from}")
        print(f"   - Válido hasta: {promo.valid_until}")
        print(f"   - Usos: Ilimitados")
        print(f"   - Estado: {'Activo' if promo.is_active else 'Inactivo'}")
        print(f"\n💡 Los usuarios pueden usar el código '{code}' para obtener reservas 100% gratis")
        
    except Exception as e:
        print(f"❌ Error creando código promocional: {e}")

if __name__ == "__main__":
    create_josemiguell_promo()
