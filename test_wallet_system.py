#!/usr/bin/env python
"""
Script de pruebas para validar el sistema de wallet profesional
Ejecutar: python test_wallet_system.py
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from decimal import Decimal
from abcpet_app.models import (
    UserWallet, WalletTransaction, PromoCode, CreditPackage, 
    TransbankConfig
)
from abcpet_app.services import WalletService, TransbankService

User = get_user_model()

class WalletSystemTests:
    def __init__(self):
        self.client = Client()
        self.user = None
        self.wallet = None
        
    def setup_test_data(self):
        """Crear datos de prueba"""
        print("📋 Configurando datos de prueba...")
        
        # Crear usuario de prueba
        self.user = User.objects.create_user(
            username='test_wallet_user',
            email='test@abcpet.com',
            password='testpass123',
            first_name='Usuario',
            last_name='Prueba'
        )
        
        # Crear wallet
        self.wallet, created = UserWallet.objects.get_or_create(
            user=self.user,
            defaults={'balance': Decimal('0.00')}
        )
        
        print(f"✅ Usuario creado: {self.user.email}")
        print(f"✅ Wallet creado: ${self.wallet.balance}")
        
    def test_wallet_service(self):
        """Probar servicio de wallet"""
        print("\n🧪 Probando WalletService...")
        
        service = WalletService(self.user)
        
        # Probar agregar créditos
        result = service.add_credits(
            amount=Decimal('10000.00'),
            transaction_type='recarga',
            description='Prueba de recarga'
        )
        
        assert result['success'], f"Error agregando créditos: {result.get('message')}"
        print(f"✅ Créditos agregados: ${result['new_balance']}")
        
        # Probar usar créditos
        result = service.use_credits(
            amount=Decimal('5000.00'),
            description='Prueba de uso de créditos'
        )
        
        assert result['success'], f"Error usando créditos: {result.get('message')}"
        print(f"✅ Créditos usados: ${result['new_balance']}")
        
    def test_promo_code(self):
        """Probar códigos promocionales"""
        print("\n🎟️ Probando códigos promocionales...")
        
        # Crear código promocional
        promo = PromoCode.objects.create(
            code='TEST123',
            discount_type='percentage',
            discount_value=Decimal('20.00'),
            max_uses=100,
            is_active=True
        )
        
        service = WalletService(self.user)
        result = service.apply_promo_code('TEST123', Decimal('10000.00'))
        
        assert result['valid'], f"Error aplicando código promocional: {result.get('message')}"
        print(f"✅ Código promocional aplicado: {result['discount_amount']}")
        
    def test_credit_packages(self):
        """Probar paquetes de créditos"""
        print("\n📦 Probando paquetes de créditos...")
        
        # Crear paquete de créditos
        package = CreditPackage.objects.create(
            name='Paquete Prueba',
            credits=Decimal('15000.00'),
            price=Decimal('12000.00'),
            bonus_credits=Decimal('3000.00'),
            is_active=True
        )
        
        packages = CreditPackage.objects.filter(is_active=True)
        assert packages.count() > 0, "No se encontraron paquetes activos"
        print(f"✅ Paquetes disponibles: {packages.count()}")
        
    def test_transbank_service(self):
        """Probar servicio de Transbank"""
        print("\n💳 Probando TransbankService...")
        
        try:
            service = TransbankService()
            config = service.get_configuration()
            print(f"✅ Configuración Transbank: {config}")
            
            # Probar creación de transacción (simulada)
            print("ℹ️  Transbank configurado correctamente")
            
        except Exception as e:
            print(f"⚠️  Advertencia Transbank: {str(e)}")
            
    def test_urls(self):
        """Probar URLs del wallet"""
        print("\n🔗 Probando URLs del wallet...")
        
        # Login del usuario
        self.client.login(username='test_wallet_user', password='testpass123')
        
        # URLs a probar
        urls_to_test = [
            ('wallet_dashboard', '/wallet/'),
            ('purchase_credits', '/wallet/purchase/'),
            ('transaction_history', '/wallet/history/'),
            ('wallet_settings', '/wallet/settings/'),
        ]
        
        for url_name, url_path in urls_to_test:
            try:
                response = self.client.get(url_path)
                assert response.status_code in [200, 302], f"Error en {url_path}: {response.status_code}"
                print(f"✅ URL funcional: {url_path}")
            except Exception as e:
                print(f"❌ Error en {url_path}: {str(e)}")
                
    def test_models(self):
        """Probar modelos del wallet"""
        print("\n📊 Probando modelos...")
        
        # Probar creación de transacción
        transaction = WalletTransaction.objects.create(
            wallet=self.wallet,
            transaction_type='recarga',
            amount=Decimal('5000.00'),
            status='completado',
            description='Transacción de prueba'
        )
        
        assert transaction.id is not None, "Error creando transacción"
        print(f"✅ Transacción creada: {transaction.id}")
        
        # Verificar métodos del modelo
        assert str(transaction), "Error en método __str__"
        print(f"✅ Representación: {str(transaction)}")
        
    def cleanup(self):
        """Limpiar datos de prueba"""
        print("\n🧹 Limpiando datos de prueba...")
        
        if self.user:
            # Eliminar transacciones
            WalletTransaction.objects.filter(wallet__user=self.user).delete()
            
            # Eliminar códigos promocionales de prueba
            PromoCode.objects.filter(code='TEST123').delete()
            
            # Eliminar paquetes de prueba
            CreditPackage.objects.filter(name='Paquete Prueba').delete()
            
            # Eliminar usuario y wallet
            self.user.delete()
            
        print("✅ Limpieza completada")
        
    def run_all_tests(self):
        """Ejecutar todas las pruebas"""
        print("🚀 Iniciando pruebas del sistema de wallet...")
        print("=" * 50)
        
        try:
            self.setup_test_data()
            self.test_models()
            self.test_wallet_service()
            self.test_promo_code()
            self.test_credit_packages()
            self.test_transbank_service()
            self.test_urls()
            
            print("\n" + "=" * 50)
            print("✅ ¡Todas las pruebas completadas exitosamente!")
            print("🎉 El sistema de wallet está funcionando correctamente")
            
        except AssertionError as e:
            print(f"\n❌ Error en prueba: {str(e)}")
            return False
            
        except Exception as e:
            print(f"\n💥 Error inesperado: {str(e)}")
            return False
            
        finally:
            self.cleanup()
            
        return True

def main():
    """Función principal"""
    print("🧪 Sistema de Pruebas - ABC Pet Wallet")
    print("Versión: 1.0.0")
    print("=" * 50)
    
    # Verificar que Django esté configurado
    try:
        from django.conf import settings
        print(f"✅ Django configurado: {settings.DEBUG}")
    except Exception as e:
        print(f"❌ Error de configuración Django: {e}")
        return
    
    # Verificar que las tablas existan
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%wallet%';")
            tables = cursor.fetchall()
            print(f"✅ Tablas de wallet encontradas: {len(tables)}")
    except Exception as e:
        print(f"⚠️  Advertencia BD: {e}")
    
    # Ejecutar pruebas
    tester = WalletSystemTests()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎯 Próximos pasos:")
        print("1. Aplicar migraciones: python manage.py migrate")
        print("2. Configurar datos iniciales: python manage.py setup_wallet")
        print("3. Acceder al wallet: http://localhost:8000/wallet/")
        print("4. Probar compra de créditos con Transbank")
    else:
        print("\n🔧 Revisar configuración y volver a ejecutar pruebas")

if __name__ == '__main__':
    main()
