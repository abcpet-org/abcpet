import os
import django
import sys
from decimal import Decimal

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser, UserWallet, WalletTransaction

def agregar_saldo_carolina():
    """Agrega $100,000 CLP al saldo de Carolina Saez"""
    
    print("\n" + "="*60)
    print("💰 AGREGANDO SALDO A CAROLINA SAEZ")
    print("="*60 + "\n")
    
    try:
        # Buscar usuario por email
        email = "peter@neuramorphic.ai"
        user = CustomUser.objects.get(email=email)
        
        print(f"✅ Usuario encontrado:")
        print(f"   Nombre: {user.get_full_name()}")
        print(f"   Email: {user.email}")
        print(f"   Username: {user.username}\n")
        
        # Obtener o crear wallet
        wallet, created = UserWallet.objects.get_or_create(user=user)
        
        saldo_anterior = wallet.balance
        print(f"💵 Saldo anterior: ${saldo_anterior:,.0f} CLP")
        
        # Agregar saldo
        monto = Decimal('100000.00')
        wallet.balance += monto
        wallet.save()
        
        print(f"➕ Monto agregado: ${monto:,.0f} CLP")
        print(f"💰 Saldo nuevo: ${wallet.balance:,.0f} CLP\n")
        
        # Crear transacción de registro
        transaction = WalletTransaction.objects.create(
            user=user,
            transaction_type='credit',
            status='completed',
            amount_clp=monto,
            credits_amount=monto,
            description='Crédito administrativo - Saldo agregado manualmente',
            payment_method='webpay'
        )
        
        print(f"📝 Transacción creada:")
        print(f"   ID: {transaction.transaction_id}")
        print(f"   Tipo: {transaction.get_transaction_type_display()}")
        print(f"   Monto: ${transaction.amount_clp:,.0f} CLP")
        print(f"   Estado: {transaction.get_status_display()}")
        print(f"   Fecha: {transaction.created_at.strftime('%d/%m/%Y %H:%M')}")
        
        print("\n" + "="*60)
        print("✅ SALDO AGREGADO EXITOSAMENTE")
        print("="*60 + "\n")
        
        print("💡 El usuario puede ver su nuevo saldo en /wallet/")
        print(f"   Saldo total disponible: ${wallet.balance:,.0f} CLP\n")
        
    except CustomUser.DoesNotExist:
        print(f"❌ ERROR: No se encontró usuario con email {email}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == '__main__':
    agregar_saldo_carolina()
