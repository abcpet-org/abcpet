#!/usr/bin/env python
"""
Script para forzar limpieza de wallets duplicados - versión agresiva
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models import UserWallet

User = get_user_model()

print("🔍 Listando TODOS los wallets en la base de datos...")
print("=" * 70)

all_wallets = UserWallet.objects.all().order_by('user_id', 'id')

wallet_map = {}
for wallet in all_wallets:
    user_id = wallet.user_id
    if user_id not in wallet_map:
        wallet_map[user_id] = []
    wallet_map[user_id].append(wallet)

print(f"Total wallets: {all_wallets.count()}")
print(f"Total usuarios: {User.objects.count()}")
print()

# Mostrar todos los wallets
for user_id, wallets in wallet_map.items():
    user = User.objects.get(id=user_id)
    print(f"👤 User ID {user_id} ({user.email}):")
    for w in wallets:
        print(f"   - Wallet ID: {w.id}, Saldo: ${w.balance}, Created: {w.created_at if hasattr(w, 'created_at') else 'N/A'}")
    print()

print("=" * 70)
print("🧹 LIMPIANDO DUPLICADOS...")
print()

deleted_count = 0
for user_id, wallets in wallet_map.items():
    if len(wallets) > 1:
        user = User.objects.get(id=user_id)
        print(f"⚠️  {user.email} tiene {len(wallets)} wallets - LIMPIANDO...")
        
        # Ordenar por ID (el más bajo es el más antiguo)
        wallets_sorted = sorted(wallets, key=lambda x: x.id)
        keep = wallets_sorted[0]
        to_delete = wallets_sorted[1:]
        
        # Sumar todos los saldos
        total_balance = sum(w.balance for w in wallets)
        
        # Actualizar saldo del wallet a mantener
        keep.balance = total_balance
        keep.save()
        
        print(f"   ✅ Manteniendo Wallet ID {keep.id} con saldo total: ${total_balance}")
        
        # Eliminar los duplicados
        for w in to_delete:
            print(f"   ❌ Eliminando Wallet ID {w.id} (saldo: ${w.balance})")
            w.delete()
            deleted_count += 1
        
        print()

print("=" * 70)
print(f"✅ Limpieza completada: {deleted_count} wallets eliminados")
print()

# Verificar estado final
print("📊 ESTADO FINAL:")
final_wallets = UserWallet.objects.all()
print(f"   Total usuarios: {User.objects.count()}")
print(f"   Total wallets: {final_wallets.count()}")
print()

for wallet in final_wallets.order_by('user__email'):
    print(f"   ✓ {wallet.user.email}: ${wallet.balance} (Wallet ID: {wallet.id})")

print()
print("✅ ¡Proceso completado!")
