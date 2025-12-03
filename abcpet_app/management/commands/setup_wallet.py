"""
Comando para configurar el sistema de monedero con datos iniciales
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from abcpet_app.models import (
    CreditPackage, PromoCode, TransbankConfig, 
    UserWalletExtended, UserWallet
)


class Command(BaseCommand):
    help = 'Configura el sistema de monedero con datos iniciales'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Resetea todos los datos existentes del monedero',
        )
        parser.add_argument(
            '--production',
            action='store_true',
            help='Configura para ambiente de producción',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🚀 Configurando sistema de monedero ABC Pet...')
        )

        if options['reset']:
            self.reset_wallet_data()

        self.create_transbank_config(options['production'])
        self.create_credit_packages()
        self.create_promo_codes()
        
        self.stdout.write(
            self.style.SUCCESS('✅ Sistema de monedero configurado exitosamente!')
        )

    def reset_wallet_data(self):
        """Resetea todos los datos del monedero (¡Cuidado en producción!)"""
        self.stdout.write('🗑️  Reseteando datos del monedero...')
        
        CreditPackage.objects.all().delete()
        PromoCode.objects.all().delete()
        TransbankConfig.objects.all().delete()
        
        self.stdout.write(
            self.style.WARNING('⚠️  Datos del monedero reseteados')
        )

    def create_transbank_config(self, production=False):
        """Crea la configuración de Transbank"""
        self.stdout.write('🏦 Configurando Transbank...')
        
        config, created = TransbankConfig.objects.get_or_create(
            defaults={
                'is_production': production,
                'commerce_code': '597052998672',  # Código de comercio oficial
                'api_key': 'fe41c6f9-0541-452e-8977-81e38d22d051' if production else 'fe41c6f9-0541-452e-8977-81e38d22d051'  # API Key oficial en producción
            }
        )
        
        if created:
            env = 'PRODUCCIÓN' if production else 'INTEGRACIÓN'
            self.stdout.write(
                self.style.SUCCESS(f'✅ Configuración Transbank creada para {env}')
            )
        else:
            self.stdout.write('ℹ️  Configuración Transbank ya existe')

    def create_credit_packages(self):
        """Crea los paquetes de créditos"""
        self.stdout.write('💰 Creando paquetes de créditos...')
        
        packages = [
            {
                'name': 'Paquete Básico',
                'description': 'Perfecto para empezar',
                'credits_amount': Decimal('10'),
                'price_clp': Decimal('5000'),
                'bonus_credits': Decimal('0'),
                'is_popular': False,
                'badge_text': '',
                'color_scheme': 'basic',
                'display_order': 1
            },
            {
                'name': 'Paquete Estándar',
                'description': 'La opción más elegida',
                'credits_amount': Decimal('25'),
                'price_clp': Decimal('10000'),
                'bonus_credits': Decimal('5'),
                'is_popular': True,
                'badge_text': 'Más Popular',
                'color_scheme': 'popular',
                'display_order': 2
            },
            {
                'name': 'Paquete Premium',
                'description': 'Máximo valor para usuarios frecuentes',
                'credits_amount': Decimal('50'),
                'price_clp': Decimal('18000'),
                'bonus_credits': Decimal('15'),
                'is_popular': False,
                'badge_text': 'Mejor Valor',
                'color_scheme': 'premium',
                'display_order': 3
            },
            {
                'name': 'Paquete Familiar',
                'description': 'Ideal para múltiples mascotas',
                'credits_amount': Decimal('100'),
                'price_clp': Decimal('30000'),
                'bonus_credits': Decimal('35'),
                'is_popular': False,
                'badge_text': 'Familia',
                'color_scheme': 'family',
                'display_order': 4
            },
            {
                'name': 'Paquete VIP',
                'description': 'La experiencia completa',
                'credits_amount': Decimal('200'),
                'price_clp': Decimal('50000'),
                'bonus_credits': Decimal('80'),
                'is_popular': False,
                'badge_text': 'VIP',
                'color_scheme': 'vip',
                'display_order': 5
            }
        ]
        
        created_count = 0
        for package_data in packages:
            package, created = CreditPackage.objects.get_or_create(
                name=package_data['name'],
                defaults=package_data
            )
            
            if created:
                created_count += 1
                self.stdout.write(f'  ✅ {package.name} - {package.total_credits} créditos por ${package.price_clp}')
        
        if created_count > 0:
            self.stdout.write(
                self.style.SUCCESS(f'✅ {created_count} paquetes de créditos creados')
            )
        else:
            self.stdout.write('ℹ️  Paquetes de créditos ya existen')

    def create_promo_codes(self):
        """Crea códigos promocionales de ejemplo"""
        self.stdout.write('🎁 Creando códigos promocionales...')
        
        now = timezone.now()
        
        promo_codes = [
            {
                'code': 'BIENVENIDO',
                'description': 'Código de bienvenida - 10% descuento',
                'discount_type': 'percentage',
                'discount_value': Decimal('10'),
                'min_purchase_amount': Decimal('5000'),
                'max_discount_amount': Decimal('2000'),
                'usage_limit': 1000,
                'valid_from': now,
                'valid_until': now + timedelta(days=365),
                'is_active': True
            },
            {
                'code': 'PRIMERAVEZ',
                'description': 'Primera compra - 5 créditos bonus',
                'discount_type': 'bonus_credits',
                'discount_value': Decimal('5'),
                'min_purchase_amount': Decimal('10000'),
                'max_discount_amount': None,
                'usage_limit': None,
                'valid_from': now,
                'valid_until': now + timedelta(days=30),
                'is_active': True
            },
            {
                'code': 'DESCUENTO5K',
                'description': 'Descuento fijo de $5.000',
                'discount_type': 'fixed_amount',
                'discount_value': Decimal('5000'),
                'min_purchase_amount': Decimal('15000'),
                'max_discount_amount': None,
                'usage_limit': 500,
                'valid_from': now,
                'valid_until': now + timedelta(days=60),
                'is_active': True
            },
            {
                'code': 'VERANO2025',
                'description': 'Promoción de verano - 15% descuento',
                'discount_type': 'percentage',
                'discount_value': Decimal('15'),
                'min_purchase_amount': Decimal('20000'),
                'max_discount_amount': Decimal('10000'),
                'usage_limit': 200,
                'valid_from': now,
                'valid_until': now + timedelta(days=90),
                'is_active': True
            },
            {
                'code': 'AMIGO10',
                'description': 'Referido de amigo - 10 créditos bonus',
                'discount_type': 'bonus_credits',
                'discount_value': Decimal('10'),
                'min_purchase_amount': Decimal('8000'),
                'max_discount_amount': None,
                'usage_limit': None,
                'valid_from': now,
                'valid_until': now + timedelta(days=180),
                'is_active': True
            }
        ]
        
        created_count = 0
        for promo_data in promo_codes:
            promo, created = PromoCode.objects.get_or_create(
                code=promo_data['code'],
                defaults=promo_data
            )
            
            if created:
                created_count += 1
                self.stdout.write(f'  ✅ {promo.code} - {promo.description}')
        
        if created_count > 0:
            self.stdout.write(
                self.style.SUCCESS(f'✅ {created_count} códigos promocionales creados')
            )
        else:
            self.stdout.write('ℹ️  Códigos promocionales ya existen')

        # Mostrar resumen de códigos activos
        active_codes = PromoCode.objects.filter(is_active=True)
        if active_codes.exists():
            self.stdout.write('\n📋 Códigos promocionales activos:')
            for code in active_codes:
                self.stdout.write(f'  🎫 {code.code} - {code.description}')
                if code.usage_limit:
                    self.stdout.write(f'     Usos: {code.usage_count}/{code.usage_limit}')
                self.stdout.write(f'     Válido hasta: {code.valid_until.strftime("%d/%m/%Y")}')
                self.stdout.write('')
