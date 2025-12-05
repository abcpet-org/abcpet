"""
Script para agregar 1 millón de créditos a Carolina Saez
Ejecutar con: python3.9 manage.py shell < agregar_creditos_carolina.py
"""
from django.contrib.auth import get_user_model
from abcpet_app.models import UserWallet

User = get_user_model()

try:
    # Buscar usuario
    usuario = User.objects.get(email='peter@neuramorphic.ai')
    print(f"✅ Usuario encontrado: {usuario.get_full_name()} ({usuario.email})")
    
    # Verificar si tiene wallet
    wallet, created = UserWallet.objects.get_or_create(
        user=usuario,
        defaults={'balance': 0}
    )
    
    if created:
        print(f"🆕 Wallet creado para el usuario")
    
    # Mostrar saldo actual
    saldo_anterior = wallet.balance
    print(f"💰 Créditos actuales: ${saldo_anterior:,}")
    
    # Agregar 1 millón
    wallet.balance += 1000000
    wallet.save()
    
    print(f"💰 Créditos nuevos: ${wallet.balance:,}")
    print(f"✅ ¡Se agregaron ${1000000:,} créditos exitosamente!")
    
except User.DoesNotExist:
    print("❌ Usuario no encontrado con email: peter@neuramorphic.ai")
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
