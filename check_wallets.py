#!/usr/bin/env python
"""
Verificar estado de wallets
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models import UserWallet

User = get_user_model()

print("\n📊 ESTADO DE WALLETS\n")
print("="*60)

for user in User.objects.all():
    wallets = UserWallet.objects.filter(user=user)
    count = wallets.count()
    
    if count == 1:
        wallet = wallets.first()
        print(f"✓ {user.username:30} | 1 wallet | Saldo: ${wallet.balance}")
    elif count > 1:
        print(f"⚠️  {user.username:30} | {count} wallets | ¡DUPLICADO!")
    else:
        print(f"❌ {user.username:30} | 0 wallets | ¡FALTA!")

print("="*60)
print(f"\nTotal usuarios: {User.objects.count()}")
print(f"Total wallets: {UserWallet.objects.count()}\n")
