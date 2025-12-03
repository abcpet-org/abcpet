#!/usr/bin/env python
"""
Script para crear wallets faltantes para todos los usuarios
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models import UserWallet

User = get_user_model()

def create_missing_wallets():
    """Crea wallets para usuarios que no tienen una"""
    users_without_wallet = []
    users_with_wallet = []
    wallets_created = 0
    
    print("🔍 Buscando usuarios sin wallet...\n")
    
    for user in User.objects.all():
        try:
            # Intentar acceder al wallet
            wallet = user.userwallet
            users_with_wallet.append(user.username)
            print(f"✓ {user.username} - Wallet existe (Saldo: ${wallet.balance})")
        except UserWallet.DoesNotExist:
            # Usuario no tiene wallet, crear uno
            users_without_wallet.append(user.username)
            UserWallet.objects.create(user=user, balance=0)
            wallets_created += 1
            print(f"➕ {user.username} - Wallet creado (Saldo inicial: $0)")
    
    print(f"\n" + "="*60)
    print(f"📊 RESUMEN:")
    print(f"   Total usuarios: {User.objects.count()}")
    print(f"   ✓ Con wallet: {len(users_with_wallet)}")
    print(f"   ➕ Wallets creados: {wallets_created}")
    print("="*60)
    
    if wallets_created > 0:
        print(f"\n✅ Se crearon {wallets_created} wallets nuevos")
    else:
        print(f"\n✅ Todos los usuarios ya tienen wallet")

if __name__ == '__main__':
    create_missing_wallets()
