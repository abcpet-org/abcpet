#!/usr/bin/env python
"""
Script para limpiar wallets duplicados y dejar solo uno por usuario
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models import UserWallet
from django.db.models import Count

User = get_user_model()

def clean_duplicate_wallets():
    """Limpia wallets duplicados dejando solo uno por usuario"""
    
    print("🔍 Buscando usuarios con wallets duplicados...\n")
    
    # Encontrar usuarios con múltiples wallets
    users_with_duplicates = UserWallet.objects.values('user').annotate(
        wallet_count=Count('id')
    ).filter(wallet_count__gt=1)
    
    duplicates_fixed = 0
    wallets_deleted = 0
    
    for item in users_with_duplicates:
        user_id = item['user']
        count = item['wallet_count']
        
        try:
            user = User.objects.get(id=user_id)
            wallets = UserWallet.objects.filter(user=user).order_by('id')
            
            print(f"👤 {user.username} tiene {count} wallets")
            
            # Mantener el primero (más antiguo) y eliminar los demás
            keeper = wallets.first()
            duplicates = wallets.exclude(id=keeper.id)
            
            for duplicate in duplicates:
                print(f"   ❌ Eliminando wallet duplicado (ID: {duplicate.id}, Saldo: ${duplicate.balance})")
                # Si el duplicado tiene saldo, sumarlo al keeper
                if duplicate.balance > 0:
                    print(f"   💰 Transfiriendo saldo ${duplicate.balance} al wallet principal")
                    keeper.balance += duplicate.balance
                    keeper.save()
                duplicate.delete()
                wallets_deleted += 1
            
            print(f"   ✓ Wallet principal (ID: {keeper.id}, Saldo final: ${keeper.balance})\n")
            duplicates_fixed += 1
            
        except User.DoesNotExist:
            print(f"⚠️  Usuario ID {user_id} no encontrado, limpiando wallets huérfanos...")
            UserWallet.objects.filter(user_id=user_id).delete()
    
    print(f"="*60)
    print(f"📊 RESUMEN:")
    print(f"   Usuarios con duplicados: {len(users_with_duplicates)}")
    print(f"   Usuarios corregidos: {duplicates_fixed}")
    print(f"   Wallets eliminados: {wallets_deleted}")
    print("="*60)
    
    # Ahora verificar que todos los usuarios tengan wallet
    print(f"\n🔍 Verificando que todos los usuarios tengan wallet...")
    
    users_without_wallet = 0
    for user in User.objects.all():
        wallet_count = UserWallet.objects.filter(user=user).count()
        if wallet_count == 0:
            UserWallet.objects.create(user=user, balance=0)
            print(f"➕ Creando wallet para {user.username}")
            users_without_wallet += 1
        elif wallet_count > 1:
            print(f"⚠️  {user.username} aún tiene {wallet_count} wallets!")
    
    if users_without_wallet > 0:
        print(f"\n✅ Se crearon {users_without_wallet} wallets nuevos")
    
    print(f"\n✅ Limpieza completada!")

if __name__ == '__main__':
    clean_duplicate_wallets()
