#!/usr/bin/env python
"""
Script para limpiar wallets duplicados directamente con query más específica
"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models import UserWallet
from django.db.models import Count

User = get_user_model()

print("🔍 Buscando todos los wallets en la base de datos...")
print()

# Listar TODOS los wallets
all_wallets = UserWallet.objects.all().order_by('user__email', 'id')
print(f"Total de wallets en DB: {all_wallets.count()}")
print()

# Agrupar por usuario
for wallet in all_wallets:
    print(f"   ID: {wallet.id} | User: {wallet.user.email} | Saldo: ${wallet.balance}")

print()
print("=" * 60)

# Encontrar usuarios con múltiples wallets
users_with_multiple = User.objects.annotate(
    wallet_count=Count('userwallet')
).filter(wallet_count__gt=1)

print(f"👥 Usuarios con múltiples wallets: {users_with_multiple.count()}")
print()

if users_with_multiple.exists():
    for user in users_with_multiple:
        wallets = UserWallet.objects.filter(user=user).order_by('id')
        print(f"👤 {user.email} tiene {wallets.count()} wallets:")
        
        # Mantener el primero (más antiguo)
        first_wallet = wallets.first()
        duplicates = wallets.exclude(id=first_wallet.id)
        
        total_balance = sum(w.balance for w in wallets)
        
        print(f"   ✅ Manteniendo wallet ID {first_wallet.id} (Saldo: ${first_wallet.balance})")
        
        # Transferir saldo de duplicados al principal
        if total_balance > first_wallet.balance:
            first_wallet.balance = total_balance
            first_wallet.save()
            print(f"   💰 Saldo total consolidado: ${total_balance}")
        
        # Eliminar duplicados
        for dup in duplicates:
            print(f"   ❌ Eliminando wallet duplicado ID {dup.id} (Saldo: ${dup.balance})")
            dup.delete()
        
        print()

print("=" * 60)
print()

# Verificar resultado final
final_count = UserWallet.objects.all().count()
user_count = User.objects.all().count()

print("📊 ESTADO FINAL:")
print(f"   Total usuarios: {user_count}")
print(f"   Total wallets: {final_count}")
print()

if final_count == user_count:
    print("✅ ¡Perfecto! Cada usuario tiene exactamente 1 wallet")
else:
    print(f"⚠️  Atención: {user_count} usuarios pero {final_count} wallets")
    
    # Crear wallets faltantes
    users_without_wallet = User.objects.filter(userwallet__isnull=True)
    if users_without_wallet.exists():
        print(f"➕ Creando {users_without_wallet.count()} wallets faltantes...")
        for user in users_without_wallet:
            UserWallet.objects.create(user=user, balance=0)
            print(f"   ✅ Wallet creado para {user.email}")

print()
print("✅ Proceso completado!")
