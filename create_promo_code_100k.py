import os
import django
import sys
from datetime import datetime, timedelta
import secrets
import string

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import PromoCode

def generar_codigo_unico():
    """Genera un código alfanumérico único de 8 caracteres"""
    caracteres = string.ascii_uppercase + string.digits
    while True:
        codigo = ''.join(secrets.choice(caracteres) for _ in range(8))
        # Asegurar que no existe
        if not PromoCode.objects.filter(code=codigo).exists():
            return codigo

def crear_codigo_promocional_100k():
    """Crea un código promocional de $100,000 CLP"""
    
    print("\n" + "="*60)
    print("🎁 CREANDO CÓDIGO PROMOCIONAL DE $100,000 CLP")
    print("="*60 + "\n")
    
    # Generar código único
    codigo = generar_codigo_unico()
    
    # Crear el código promocional
    try:
        promo = PromoCode.objects.create(
            code=codigo,
            description='Código promocional especial de $100,000 CLP - Válido por 1 año',
            discount_type='bonus_credits',
            discount_value=100000.00,
            min_purchase_amount=0,
            max_discount_amount=None,
            usage_limit=1,  # Solo puede usarse 1 vez
            usage_count=0,
            valid_from=datetime.now(),
            valid_until=datetime.now() + timedelta(days=365),  # Válido por 1 año
            is_active=True
        )
        
        print("✅ CÓDIGO CREADO EXITOSAMENTE\n")
        print(f"📋 Código:           {promo.code}")
        print(f"💰 Valor:            ${promo.discount_value:,.0f} CLP")
        print(f"🔢 Tipo:             {promo.get_discount_type_display()}")
        print(f"📅 Fecha creación:   {promo.created_at.strftime('%d/%m/%Y %H:%M')}")
        print(f"📅 Válido desde:     {promo.valid_from.strftime('%d/%m/%Y')}")
        print(f"📅 Válido hasta:     {promo.valid_until.strftime('%d/%m/%Y')}")
        print(f"🔄 Usos máximos:     {promo.usage_limit}")
        print(f"✓  Estado:           {'Activo' if promo.is_active else 'Inactivo'}")
        print(f"\n📝 Descripción: {promo.description}")
        
        print("\n" + "="*60)
        print("🎯 INSTRUCCIONES DE USO:")
        print("="*60)
        print(f"\n1. Copia este código: {promo.code}")
        print("2. Ve a tu cartera/wallet en ABCPet")
        print("3. Busca la opción 'Aplicar código promocional'")
        print("4. Ingresa el código y confirma")
        print("5. Se acreditarán $100,000 CLP a tu cuenta")
        
        print("\n⚠️  IMPORTANTE:")
        print("   • Este código solo puede usarse 1 vez")
        print("   • Es válido hasta " + promo.valid_until.strftime('%d/%m/%Y'))
        print("   • Una vez usado, quedará desactivado automáticamente")
        
        print("\n✨ ¡Disfruta tu crédito promocional!\n")
        
        return promo
        
    except Exception as e:
        print(f"❌ ERROR al crear código promocional: {e}")
        return None

if __name__ == '__main__':
    crear_codigo_promocional_100k()
