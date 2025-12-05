"""
Servicios para el sistema de monedero con integración de Transbank
"""
import logging
import uuid
from decimal import Decimal
from django.conf import settings
from django.utils import timezone
from django.urls import reverse
from transbank.webpay.webpay_plus.transaction import Transaction
from transbank.webpay.oneclick.mall_inscription import MallInscription
from transbank.webpay.oneclick.mall_transaction import MallTransaction as OneclickMallTransaction
from transbank.common.integration_type import IntegrationType
from transbank.common.integration_commerce_codes import IntegrationCommerceCodes
from transbank.common.integration_api_keys import IntegrationApiKeys
from transbank.common.options import WebpayOptions
from .models import (
    TransbankConfig, WalletTransaction, UserWallet, 
    PromoCode, PromoCodeUsage, CreditPackage, UserWalletExtended,
    UserCardInscription
)

logger = logging.getLogger(__name__)


class TransbankService:
    """Servicio para manejar pagos con Transbank"""
    
    def __init__(self):
        self.config = self.get_transbank_config()
        self.configure_transbank()
    
    def get_transbank_config(self):
        """Obtiene la configuración de Transbank"""
        try:
            config = TransbankConfig.objects.first()
            if not config:
                # Crear configuración por defecto para integración/testing
                config = TransbankConfig.objects.create(
                    is_production=False,
                    commerce_code='',
                    api_key=''
                )
                logger.info("Configuración de Transbank creada automáticamente (modo testing)")
            return config
        except Exception as e:
            logger.error(f"Error al obtener configuración de Transbank: {e}")
            # Crear configuración por defecto en caso de error
            return TransbankConfig.objects.create(
                is_production=False,
                commerce_code='',
                api_key=''
            )
    
    def configure_transbank(self):
        """Configura Transbank según el ambiente"""
        if self.config.is_production:
            # Configuración para producción usando WebpayOptions
            # Según documentación oficial de Transbank
            options = WebpayOptions(
                commerce_code=self.config.commerce_code,
                api_key=self.config.api_key,
                integration_type=IntegrationType.LIVE
            )
            self.transaction = Transaction(options)
            logger.info(f"Transbank configurado para PRODUCCIÓN - Comercio: {self.config.commerce_code}")
        else:
            # Configuración para integración/testing
            Transaction.commerce_code = IntegrationCommerceCodes.WEBPAY_PLUS
            Transaction.api_key = IntegrationApiKeys.WEBPAY
            Transaction.integration_type = IntegrationType.TEST
            self.transaction = Transaction()
            logger.info("Transbank configurado para INTEGRACIÓN/TESTING")
    
    def create_payment(self, user, credit_package=None, custom_amount=None, promo_code=None):
        """Crea una transacción de pago con Transbank"""
        try:
            # Determinar montos según el tipo de compra
            if custom_amount:
                # Monto personalizado (1:1)
                base_amount = int(custom_amount)
                credits_to_add = int(custom_amount)  # 1:1
                description = f"Recarga de saldo: ${custom_amount:,}"
            elif credit_package:
                # Paquete predefinido
                base_amount = int(credit_package.price_clp)
                credits_to_add = credit_package.total_credits
                description = f"Compra de {credit_package.name}"
            else:
                raise ValueError("Se requiere credit_package o custom_amount")
            
            discount = 0
            
            if promo_code and promo_code.is_valid():
                discount = promo_code.calculate_discount(base_amount)
                if promo_code.discount_type == 'bonus_credits':
                    # Para créditos bonus, no aplicamos descuento al monto
                    discount = 0
            
            final_amount = max(base_amount - int(discount), 100)  # Mínimo $100
            
            # Crear transacción en la base de datos
            transaction = WalletTransaction.objects.create(
                user=user,
                transaction_type='credit_purchase',
                amount_clp=final_amount,
                credits_amount=credits_to_add,
                description=description,
                metadata={
                    'credit_package_id': credit_package.id if credit_package else None,
                    'custom_amount': custom_amount if custom_amount else None,
                    'original_amount': base_amount,
                    'discount_applied': int(discount),
                    'promo_code': promo_code.code if promo_code else None
                }
            )
            
            # Generar orden de compra única
            buy_order = f"ORD_{transaction.id}_{timezone.now().strftime('%Y%m%d%H%M%S')}"
            session_id = str(uuid.uuid4())
            
            # URLs de retorno
            return_url = self.get_return_url()
            logger.info(f"URL de retorno configurada: {return_url}")
            
            # Crear transacción en Transbank
            response = self.transaction.create(
                buy_order=buy_order,
                session_id=session_id,
                amount=final_amount,
                return_url=return_url
            )
            
            # Manejar respuesta como diccionario si es necesario
            if isinstance(response, dict):
                token = response.get('token')
                url = response.get('url')
            else:
                token = response.token
                url = response.url
            
            # Actualizar transacción con datos de Transbank
            transaction.transbank_token = token
            transaction.transbank_buy_order = buy_order
            transaction.transbank_session_id = session_id
            transaction.status = 'processing'
            transaction.save()
            
            logger.info(f"Transacción creada: {transaction.transaction_id}, Token: {token}")
            
            return {
                'success': True,
                'transaction': transaction,
                'payment_url': url,
                'token': token
            }
            
        except Exception as e:
            logger.error(f"Error creando pago: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def confirm_payment(self, token):
        """Confirma el pago con Transbank"""
        try:
            # Buscar transacción
            transaction = WalletTransaction.objects.get(transbank_token=token)
            
            # Obtener respuesta de Transbank
            try:
                response = self.transaction.commit(token)
            except Exception as transbank_error:
                # Error en la comunicación con Transbank (posible cancelación)
                logger.warning(f"Error al confirmar con Transbank para token {token}: {str(transbank_error)}")
                
                # Marcar como cancelada si no se puede confirmar
                transaction.status = 'cancelled'
                transaction.metadata = transaction.metadata or {}
                transaction.metadata['cancellation_info'] = {
                    'timestamp': timezone.now().isoformat(),
                    'reason': 'Transbank commit failed',
                    'error': str(transbank_error),
                    'token': token
                }
                transaction.save()
                
                return {
                    'success': False,
                    'transaction': transaction,
                    'message': 'La transacción fue cancelada o no pudo ser confirmada'
                }
            
            # Manejar respuesta como diccionario si es necesario
            if isinstance(response, dict):
                response_data = response
            else:
                # Convertir objeto a diccionario - CAPTURAR TODOS LOS CAMPOS SEGÚN DOCUMENTACIÓN OFICIAL
                response_data = {
                    'vci': getattr(response, 'vci', None),  # Verification Code Indicator - AGREGADO
                    'amount': getattr(response, 'amount', None),
                    'status': getattr(response, 'status', None),
                    'buy_order': getattr(response, 'buy_order', None),
                    'session_id': getattr(response, 'session_id', None),
                    'card_detail': getattr(response, 'card_detail', None),
                    'accounting_date': getattr(response, 'accounting_date', None),
                    'transaction_date': getattr(response, 'transaction_date', None),
                    'authorization_code': getattr(response, 'authorization_code', None),
                    'payment_type_code': getattr(response, 'payment_type_code', None),
                    'response_code': getattr(response, 'response_code', None),
                    'installments_number': getattr(response, 'installments_number', None),
                    'installments_amount': getattr(response, 'installments_amount', None),
                    'balance': getattr(response, 'balance', None),
                    'prepaid_balance': getattr(response, 'prepaid_balance', None)  # Campo adicional para prepago
                }
            
            # Guardar respuesta completa en transbank_response
            transaction.transbank_response = response_data
            
            # GUARDAR INFORMACIÓN COMPLETA EN METADATA PARA REPORTES
            if not transaction.metadata:
                transaction.metadata = {}
            
            # Agregar información de respuesta de Transbank a metadata
            transaction.metadata['transbank_response'] = response_data
            
            # Agregar información de tarjeta si está disponible
            if response_data.get('card_detail'):
                transaction.metadata['card_detail'] = response_data['card_detail']
                
            # Agregar información de sesión si está disponible  
            transaction.metadata['session_info'] = {
                'timestamp': timezone.now().isoformat(),
                'response_status': response_data.get('status'),
                'authorization_code': response_data.get('authorization_code'),
                'payment_type': response_data.get('payment_type_code'),
                'token': token  # SIEMPRE incluir el token
            }
            
            # Verificar si el pago fue aprobado
            status = response_data.get('status')
            response_code = response_data.get('response_code')
            
            # Detectar cancelaciones específicas de Transbank
            if (status == 'FAILED' and response_code in [-1, -2, -3, -4, -5, -6, -7, -8]) or \
               (status in ['CANCELLED', 'ABORTED', 'TIMEOUT']) or \
               (response_code in [-1, -2, -3, -4, -5, -6, -7, -8, -97, -98]):
                # Transacción cancelada por el usuario o timeout
                transaction.status = 'cancelled'
                transaction.metadata['cancellation_info'] = {
                    'timestamp': timezone.now().isoformat(),
                    'reason': 'User cancellation or timeout',
                    'status': status,
                    'response_code': response_code,
                    'token': token
                }
                transaction.save()
                
                logger.info(f"Transacción cancelada por usuario: {transaction.transaction_id}, Token: {token}, Código: {response_code}")
                
                return {
                    'success': False,
                    'transaction': transaction,
                    'message': 'La transacción fue cancelada por el usuario'
                }
            elif status == 'AUTHORIZED' and response_code == 0:
                # Pago exitoso - CAMBIAR ESTADO Y GUARDAR
                transaction.status = 'completed'
                transaction.completed_at = timezone.now()
                transaction.save()  # ¡CRÍTICO: Guardar aquí!
                
                # Agregar créditos al monedero
                self.add_credits_to_wallet(transaction)
                
                # Aplicar código promocional si existe
                if transaction.metadata.get('promo_code'):
                    self.apply_promo_code(transaction)
                
                logger.info(f"Pago confirmado exitosamente: {transaction.transaction_id} - Estado: {transaction.status}, Token: {token}")
                
                return {
                    'success': True,
                    'transaction': transaction,
                    'message': 'Pago procesado exitosamente'
                }
            else:
                # Pago rechazado (error bancario)
                transaction.status = 'failed'
                transaction.metadata['failure_info'] = {
                    'timestamp': timezone.now().isoformat(),
                    'reason': 'Payment rejected by bank',
                    'status': status,
                    'response_code': response_code,
                    'token': token
                }
                transaction.save()  # ¡CRÍTICO: Guardar aquí también!
                
                logger.warning(f"Pago rechazado: {transaction.transaction_id}, Token: {token}, Código: {response_code}")
                
                return {
                    'success': False,
                    'transaction': transaction,
                    'message': 'El pago fue rechazado por el banco'
                }
                
        except WalletTransaction.DoesNotExist:
            logger.error(f"Transacción no encontrada para token: {token}")
            return {
                'success': False,
                'error': 'Transacción no encontrada'
            }
        except Exception as e:
            logger.error(f"Error confirmando pago: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_credits_to_wallet(self, transaction):
        """Agrega créditos al monedero del usuario"""
        user = transaction.user
        credits_to_add = transaction.credits_amount
        
        # Obtener o crear monedero
        wallet, created = UserWallet.objects.get_or_create(
            user=user,
            defaults={'balance': Decimal('0')}
        )
        
        # Agregar créditos
        wallet.balance += credits_to_add
        wallet.save()
        
        # Actualizar estadísticas del monedero extendido
        wallet_extended, created = UserWalletExtended.objects.get_or_create(
            user=user,
            defaults={
                'total_credits_purchased': Decimal('0'),
                'total_amount_spent': Decimal('0')
            }
        )
        
        wallet_extended.total_credits_purchased += credits_to_add
        wallet_extended.total_amount_spent += transaction.amount_clp
        wallet_extended.save()
        
        logger.info(f"Créditos agregados: {credits_to_add} para usuario {user.email}")
    
    def apply_promo_code(self, transaction):
        """Aplica código promocional"""
        promo_code_str = transaction.metadata.get('promo_code')
        if not promo_code_str:
            return
        
        try:
            promo_code = PromoCode.objects.get(code=promo_code_str)
            
            if promo_code.discount_type == 'bonus_credits':
                # Agregar créditos bonus
                wallet, created = UserWallet.objects.get_or_create(
                    user=transaction.user,
                    defaults={'balance': 0}
                )
                wallet.balance += promo_code.discount_value
                wallet.save()
                
                # Registrar uso del código
                PromoCodeUsage.objects.create(
                    user=transaction.user,
                    promo_code=promo_code,
                    transaction=transaction,
                    discount_applied=promo_code.discount_value
                )
                
                # Incrementar contador de uso
                promo_code.usage_count += 1
                promo_code.save()
                
                logger.info(f"Código promocional aplicado: {promo_code.code}, Bonus: {promo_code.discount_value}")
        
        except PromoCode.DoesNotExist:
            logger.warning(f"Código promocional no encontrado: {promo_code_str}")
    
    def refund_transaction(self, transaction, amount=None):
        """Anula o reversa una transacción en Transbank"""
        try:
            # Verificar que la transacción esté completada
            if transaction.status != 'completed':
                return {
                    'success': False,
                    'error': 'Solo se pueden anular transacciones completadas'
                }
            
            # Si no se especifica monto, anular el total
            if amount is None:
                amount = transaction.amount_clp
            
            # Llamar al servicio de anulación de Transbank
            response = self.transaction.refund(
                token=transaction.transbank_token,
                amount=int(amount)
            )
            
            # Manejar respuesta
            if isinstance(response, dict):
                response_data = response
            else:
                response_data = {
                    'type': getattr(response, 'type', None),
                    'authorization_code': getattr(response, 'authorization_code', None),
                    'authorization_date': getattr(response, 'authorization_date', None),
                    'nullified_amount': getattr(response, 'nullified_amount', None),
                    'balance': getattr(response, 'balance', None),
                    'response_code': getattr(response, 'response_code', None)
                }
            
            # Actualizar transacción con información de anulación
            transaction.metadata = transaction.metadata or {}
            transaction.metadata['refund_info'] = {
                'timestamp': timezone.now().isoformat(),
                'refund_amount': amount,
                'refund_response': response_data,
                'token_used': transaction.transbank_token
            }
            
            # Si es anulación exitosa
            if response_data.get('response_code') == 0:
                transaction.status = 'refunded'
                transaction.save()
                
                # Descontar créditos del monedero si corresponde
                if amount == transaction.amount_clp:
                    # Anulación total - quitar todos los créditos
                    self.remove_credits_from_wallet(transaction, transaction.credits_amount)
                else:
                    # Anulación parcial - calcular créditos proporcionales
                    credits_to_remove = (amount / transaction.amount_clp) * transaction.credits_amount
                    self.remove_credits_from_wallet(transaction, credits_to_remove)
                
                logger.info(f"Transacción anulada exitosamente: {transaction.transaction_id}, Token: {transaction.transbank_token}")
                
                return {
                    'success': True,
                    'transaction': transaction,
                    'refund_data': response_data,
                    'message': 'Transacción anulada exitosamente'
                }
            else:
                return {
                    'success': False,
                    'error': 'Error al procesar la anulación',
                    'response_data': response_data
                }
                
        except Exception as e:
            logger.error(f"Error al anular transacción {transaction.transaction_id}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def remove_credits_from_wallet(self, transaction, credits_to_remove):
        """Remueve créditos del monedero por anulación"""
        try:
            wallet, created = UserWallet.objects.get_or_create(
                user=transaction.user,
                defaults={'balance': 0}
            )
            
            # Verificar que hay suficientes créditos
            if wallet.balance >= credits_to_remove:
                wallet.balance -= credits_to_remove
                wallet.save()
                
                # Crear registro de la anulación
                WalletTransaction.objects.create(
                    user=transaction.user,
                    transaction_type='refund',
                    amount_clp=-transaction.amount_clp,  # Negativo para anulación
                    credits_amount=-credits_to_remove,  # Negativo para remoción
                    status='completed',
                    description=f"Anulación de {transaction.transaction_id}",
                    metadata={'original_transaction_id': transaction.transaction_id},
                    completed_at=timezone.now()
                )
                
                logger.info(f"Créditos removidos por anulación: {credits_to_remove} para usuario {transaction.user.email}")
            else:
                logger.warning(f"Usuario {transaction.user.email} no tiene suficientes créditos para anulación")
                
        except UserWallet.DoesNotExist:
            logger.error(f"Monedero no encontrado para usuario {transaction.user.email}")
    
    def get_transaction_status(self, transaction):
        """Consulta el estado de una transacción en Transbank"""
        try:
            response = self.transaction.status(transaction.transbank_token)
            
            # Manejar respuesta
            if isinstance(response, dict):
                return {
                    'success': True,
                    'status_data': response
                }
            else:
                status_data = {
                    'vci': getattr(response, 'vci', None),
                    'amount': getattr(response, 'amount', None),
                    'status': getattr(response, 'status', None),
                    'buy_order': getattr(response, 'buy_order', None),
                    'session_id': getattr(response, 'session_id', None),
                    'card_detail': getattr(response, 'card_detail', None),
                    'accounting_date': getattr(response, 'accounting_date', None),
                    'transaction_date': getattr(response, 'transaction_date', None),
                    'authorization_code': getattr(response, 'authorization_code', None),
                    'payment_type_code': getattr(response, 'payment_type_code', None),
                    'response_code': getattr(response, 'response_code', None),
                    'installments_number': getattr(response, 'installments_number', None),
                    'balance': getattr(response, 'balance', None)
                }
                
                return {
                    'success': True,
                    'status_data': status_data
                }
                
        except Exception as e:
            logger.error(f"Error consultando estado de transacción {transaction.transaction_id}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_return_url(self):
        """Obtiene la URL de retorno para Transbank"""
        # Usar variable de entorno o configuración para el dominio
        from django.conf import settings
        
        # Si estamos en producción, usar el dominio real
        if hasattr(settings, 'RENDER_EXTERNAL_HOSTNAME') and settings.RENDER_EXTERNAL_HOSTNAME and settings.RENDER_EXTERNAL_HOSTNAME.strip():
            # En Render, usar la URL de producción
            base_url = f"https://{settings.RENDER_EXTERNAL_HOSTNAME}"
        elif hasattr(settings, 'SITE_URL') and settings.SITE_URL and settings.SITE_URL.strip():
            # Si hay una configuración personalizada
            base_url = settings.SITE_URL
        else:
            # Fallback para desarrollo local - usar puerto 8001
            base_url = "http://127.0.0.1:8001"
        
        # Retornar a la vista de procesamiento de pago
        return f"{base_url}/wallet/payment-return/"


class WalletService:
    """Servicio para manejar operaciones del monedero"""
    
    @staticmethod
    def get_user_balance(user):
        """Obtiene el saldo del usuario"""
        try:
            wallet, created = UserWallet.objects.get_or_create(
                user=user,
                defaults={'balance': 0}
            )
            return wallet.balance
        except Exception:
            return Decimal('0')
    
    @staticmethod
    def can_afford(user, amount):
        """Verifica si el usuario puede pagar el monto"""
        balance = WalletService.get_user_balance(user)
        return balance >= amount
    
    @staticmethod
    def deduct_credits(user, amount, description="Pago de reserva"):
        """Deduce créditos del monedero"""
        try:
            wallet, created = UserWallet.objects.get_or_create(
                user=user,
                defaults={'balance': 0}
            )
            
            if wallet.balance >= amount:
                wallet.balance -= amount
                wallet.save()
                
                # Registrar transacción
                transaction = WalletTransaction.objects.create(
                    user=user,
                    transaction_type='booking_payment',
                    amount_clp=0,  # No hay monto en CLP para pagos con créditos
                    credits_amount=-amount,  # Negativo porque se deduce
                    status='completed',
                    description=description,
                    completed_at=timezone.now()
                )
                
                # Actualizar estadísticas
                wallet_extended, _ = UserWalletExtended.objects.get_or_create(
                    user=user,
                    defaults={'total_credits_used': Decimal('0')}
                )
                wallet_extended.total_credits_used += amount
                wallet_extended.save()
                
                return True, transaction
            else:
                return False, None
                
        except UserWallet.DoesNotExist:
            return False, None
    
    @staticmethod
    def add_credits(user, amount, description="Créditos agregados"):
        """Agrega créditos al monedero"""
        wallet, created = UserWallet.objects.get_or_create(
            user=user,
            defaults={'balance': Decimal('0')}
        )
        
        wallet.balance += amount
        wallet.save()
        
        # Registrar transacción
        transaction = WalletTransaction.objects.create(
            user=user,
            transaction_type='admin_adjustment',
            amount_clp=0,
            credits_amount=amount,
            status='completed',
            description=description,
            completed_at=timezone.now()
        )
        
        return transaction
    
    @staticmethod
    def get_transaction_history(user, limit=50):
        """Obtiene el historial de transacciones"""
        return WalletTransaction.objects.filter(user=user).order_by('-created_at')[:limit]
    
    @staticmethod
    def validate_promo_code(code, user, amount=None):
        """Valida un código promocional"""
        try:
            promo_code = PromoCode.objects.get(code=code.upper())
            
            if not promo_code.is_valid():
                return False, "El código promocional no es válido o ha expirado"
            
            # Verificar si el usuario ya lo usó
            if PromoCodeUsage.objects.filter(user=user, promo_code=promo_code).exists():
                return False, "Ya has usado este código promocional"
            
            # Verificar monto mínimo si se proporciona
            if amount and amount < promo_code.min_purchase_amount:
                return False, f"El monto mínimo para este código es ${promo_code.min_purchase_amount:,.0f}"
            
            return True, promo_code
            
        except PromoCode.DoesNotExist:
            return False, "Código promocional no encontrado"


class OneclickMallService:
    """Servicio para manejar Oneclick Mall - inscripción y pagos con tarjetas guardadas"""
    
    def __init__(self):
        self.config = self.get_transbank_config()
        self.configure_oneclick()
    
    def get_transbank_config(self):
        """Obtiene la configuración de Transbank"""
        try:
            return TransbankConfig.objects.first()
        except TransbankConfig.DoesNotExist:
            return TransbankConfig.objects.create()
    
    def configure_oneclick(self):
        """Configura Oneclick Mall según el ambiente"""
        if self.config.is_production:
            # Configuración para producción
            options = WebpayOptions(
                commerce_code=self.config.commerce_code,
                api_key=self.config.api_key,
                integration_type=IntegrationType.LIVE
            )
            self.inscription = MallInscription(options)
            self.transaction = OneclickMallTransaction(options)
            logger.info(f"Oneclick Mall configurado para PRODUCCIÓN - Comercio: {self.config.commerce_code}")
        else:
            # Configuración para integración/testing
            MallInscription.commerce_code = IntegrationCommerceCodes.ONECLICK_MALL
            MallInscription.api_key = IntegrationApiKeys.WEBPAY
            MallInscription.integration_type = IntegrationType.TEST
            
            OneclickMallTransaction.commerce_code = IntegrationCommerceCodes.ONECLICK_MALL
            OneclickMallTransaction.api_key = IntegrationApiKeys.WEBPAY
            OneclickMallTransaction.integration_type = IntegrationType.TEST
            
            self.inscription = MallInscription()
            self.transaction = OneclickMallTransaction()
            logger.info("Oneclick Mall configurado para INTEGRACIÓN/TESTING")
    
    def start_inscription(self, user, email, return_url=None):
        """Inicia el proceso de inscripción de una tarjeta"""
        try:
            # Generar username único para la inscripción
            username = f"user_{user.id}_{timezone.now().strftime('%Y%m%d%H%M%S')}"
            
            # URL de retorno por defecto
            if not return_url:
                return_url = self.get_inscription_return_url()
            
            # Iniciar inscripción en Transbank
            response = self.inscription.start(
                username=username,
                email=email,
                response_url=return_url
            )
            
            # Manejar respuesta
            if isinstance(response, dict):
                token = response.get('token')
                url_webpay = response.get('url_webpay')
            else:
                token = response.token
                url_webpay = response.url_webpay
            
            logger.info(f"Inscripción iniciada para usuario {user.email}, Token: {token}")
            
            return {
                'success': True,
                'token': token,
                'url_webpay': url_webpay,
                'username': username
            }
            
        except Exception as e:
            logger.error(f"Error iniciando inscripción: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def finish_inscription(self, token):
        """Completa el proceso de inscripción de una tarjeta"""
        try:
            # Confirmar inscripción con Transbank
            response = self.inscription.finish(token)
            
            # Manejar respuesta
            if isinstance(response, dict):
                response_data = response
            else:
                response_data = {
                    'response_code': getattr(response, 'response_code', None),
                    'tbk_user': getattr(response, 'tbk_user', None),
                    'authorization_code': getattr(response, 'authorization_code', None),
                    'card_type': getattr(response, 'card_type', None),
                    'card_number': getattr(response, 'card_number', None)
                }
            
            # Verificar si la inscripción fue exitosa
            if response_data.get('response_code') == 0:
                return {
                    'success': True,
                    'response_data': response_data,
                    'tbk_user': response_data.get('tbk_user'),
                    'card_detail': {
                        'card_type': response_data.get('card_type'),
                        'card_number': response_data.get('card_number'),
                        'authorization_code': response_data.get('authorization_code')
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'Inscripción rechazada por Transbank',
                    'response_data': response_data
                }
                
        except Exception as e:
            logger.error(f"Error finalizando inscripción: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def save_user_card(self, user, inscription_result, set_as_default=False):
        """Guarda la tarjeta inscrita del usuario"""
        try:
            response_data = inscription_result['response_data']
            card_detail = inscription_result['card_detail']
            
            # Crear registro de tarjeta inscrita
            card_inscription = UserCardInscription.objects.create(
                user=user,
                card_token=response_data['tbk_user'],
                card_detail=card_detail,
                card_number=card_detail['card_number'][-4:],  # Últimos 4 dígitos
                card_type=card_detail['card_type'],
                is_default=set_as_default,
                transbank_response=response_data
            )
            
            logger.info(f"Tarjeta guardada para usuario {user.email}: **** {card_inscription.card_number}")
            
            return {
                'success': True,
                'card_inscription': card_inscription
            }
            
        except Exception as e:
            logger.error(f"Error guardando tarjeta: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_oneclick_payment(self, user, credit_package, card_inscription=None, promo_code=None):
        """Crea un pago usando Oneclick Mall"""
        try:
            # Si no se especifica tarjeta, usar la por defecto
            if not card_inscription:
                card_inscription = UserCardInscription.objects.filter(
                    user=user, 
                    is_active=True, 
                    is_default=True
                ).first()
                
                if not card_inscription:
                    return {
                        'success': False,
                        'error': 'No tienes tarjetas guardadas activas'
                    }
            
            # Calcular montos
            base_amount = int(credit_package.price_clp)
            discount = 0
            
            if promo_code and promo_code.is_valid():
                discount = promo_code.calculate_discount(base_amount)
                if promo_code.discount_type == 'bonus_credits':
                    discount = 0
            
            final_amount = max(base_amount - int(discount), 100)  # Mínimo $100
            
            # Crear transacción en la base de datos
            transaction = WalletTransaction.objects.create(
                user=user,
                transaction_type='credit_purchase',
                payment_method='oneclick',
                card_inscription=card_inscription,
                amount_clp=final_amount,
                credits_amount=credit_package.total_credits,
                description=f"Compra de {credit_package.name} (Oneclick)",
                metadata={
                    'credit_package_id': credit_package.id,
                    'original_amount': base_amount,
                    'discount_applied': int(discount),
                    'promo_code': promo_code.code if promo_code else None,
                    'card_token': card_inscription.card_token
                }
            )
            
            # Generar orden de compra única
            buy_order = f"OCM_{transaction.id}_{timezone.now().strftime('%Y%m%d%H%M%S')}"
            
            # Crear transacción Oneclick en Transbank
            details = [{
                'commerce_code': self.config.commerce_code,
                'buy_order': buy_order,
                'amount': final_amount,
                'installments_number': 1
            }]
            
            response = self.transaction.authorize(
                username=card_inscription.card_token,
                tbk_user=card_inscription.card_token,
                details=details
            )
            
            # Manejar respuesta
            if isinstance(response, dict):
                response_data = response
            else:
                response_data = {
                    'buy_order': getattr(response, 'buy_order', None),
                    'card_detail': getattr(response, 'card_detail', None),
                    'accounting_date': getattr(response, 'accounting_date', None),
                    'transaction_date': getattr(response, 'transaction_date', None),
                    'details': getattr(response, 'details', [])
                }
            
            # Verificar resultado del pago
            details = response_data.get('details', [])
            if details and len(details) > 0:
                detail = details[0]
                response_code = detail.get('response_code', -1)
                
                # Actualizar transacción
                transaction.transbank_token = card_inscription.card_token
                transaction.transbank_buy_order = buy_order
                transaction.transbank_response = response_data
                
                if response_code == 0:
                    # Pago exitoso
                    transaction.status = 'completed'
                    transaction.completed_at = timezone.now()
                    transaction.save()
                    
                    # Agregar créditos al monedero
                    self.add_credits_to_wallet(transaction)
                    
                    # Aplicar código promocional si existe
                    if promo_code:
                        self.apply_promo_code(transaction, promo_code)
                    
                    # Actualizar último uso de la tarjeta
                    card_inscription.last_used_at = timezone.now()
                    card_inscription.save()
                    
                    logger.info(f"Pago Oneclick exitoso: {transaction.transaction_id}")
                    
                    return {
                        'success': True,
                        'transaction': transaction,
                        'message': 'Pago procesado exitosamente con tu tarjeta guardada'
                    }
                else:
                    # Pago rechazado
                    transaction.status = 'failed'
                    transaction.save()
                    
                    return {
                        'success': False,
                        'transaction': transaction,
                        'error': 'El pago fue rechazado'
                    }
            else:
                transaction.status = 'failed'
                transaction.save()
                
                return {
                    'success': False,
                    'transaction': transaction,
                    'error': 'Error en la respuesta de Transbank'
                }
                
        except Exception as e:
            logger.error(f"Error creando pago Oneclick: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_credits_to_wallet(self, transaction):
        """Agrega créditos al monedero del usuario"""
        user = transaction.user
        credits_to_add = transaction.credits_amount
        
        # Obtener o crear monedero
        wallet, created = UserWallet.objects.get_or_create(
            user=user,
            defaults={'balance': Decimal('0')}
        )
        
        # Agregar créditos
        wallet.balance += credits_to_add
        wallet.save()
        
        # Actualizar estadísticas
        wallet_extended, created = UserWalletExtended.objects.get_or_create(
            user=user,
            defaults={
                'total_credits_purchased': Decimal('0'),
                'total_amount_spent': Decimal('0')
            }
        )
        
        wallet_extended.total_credits_purchased += credits_to_add
        wallet_extended.total_amount_spent += transaction.amount_clp
        wallet_extended.save()
        
        logger.info(f"Créditos agregados vía Oneclick: {credits_to_add} para {user.email}")
    
    def apply_promo_code(self, transaction, promo_code):
        """Aplica código promocional en pagos Oneclick"""
        try:
            if promo_code.discount_type == 'bonus_credits':
                # Agregar créditos bonus
                wallet, created = UserWallet.objects.get_or_create(
                    user=transaction.user,
                    defaults={'balance': 0}
                )
                wallet.balance += promo_code.discount_value
                wallet.save()
                
                # Registrar uso del código
                PromoCodeUsage.objects.create(
                    user=transaction.user,
                    promo_code=promo_code,
                    transaction=transaction,
                    discount_applied=promo_code.discount_value
                )
                
                # Incrementar contador de uso
                promo_code.usage_count += 1
                promo_code.save()
                
                logger.info(f"Código promocional aplicado en Oneclick: {promo_code.code}")
        
        except Exception as e:
            logger.error(f"Error aplicando código promocional en Oneclick: {str(e)}")
    
    def delete_user_card(self, user, card_inscription):
        """Elimina una tarjeta guardada del usuario"""
        try:
            # Verificar que la tarjeta pertenece al usuario
            if card_inscription.user != user:
                return {
                    'success': False,
                    'error': 'No tienes permisos para eliminar esta tarjeta'
                }
            
            # Eliminar inscripción en Transbank
            response = self.inscription.delete(card_inscription.card_token)
            
            # Eliminar registro local
            card_inscription.delete()
            
            logger.info(f"Tarjeta eliminada para usuario {user.email}: **** {card_inscription.card_number}")
            
            return {
                'success': True,
                'message': 'Tarjeta eliminada exitosamente'
            }
            
        except Exception as e:
            logger.error(f"Error eliminando tarjeta: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_user_cards(self, user):
        """Obtiene las tarjetas activas de un usuario"""
        return UserCardInscription.objects.filter(
            user=user, 
            is_active=True
        ).order_by('-is_default', '-last_used_at')
    
    def set_default_card(self, user, card_inscription):
        """Establece una tarjeta como la por defecto"""
        try:
            # Verificar que la tarjeta pertenece al usuario
            if card_inscription.user != user:
                return {
                    'success': False,
                    'error': 'No tienes permisos para modificar esta tarjeta'
                }
            
            # Desmarcar otras tarjetas como default
            UserCardInscription.objects.filter(
                user=user, 
                is_default=True
            ).exclude(pk=card_inscription.pk).update(is_default=False)
            
            # Marcar esta como default
            card_inscription.is_default = True
            card_inscription.save()
            
            return {
                'success': True,
                'message': 'Tarjeta establecida como predeterminada'
            }
            
        except Exception as e:
            logger.error(f"Error estableciendo tarjeta por defecto: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_inscription_return_url(self):
        """Obtiene la URL de retorno para inscripción"""
        from django.conf import settings
        
        if hasattr(settings, 'RENDER_EXTERNAL_HOSTNAME'):
            base_url = f"https://{settings.RENDER_EXTERNAL_HOSTNAME}"
        elif hasattr(settings, 'SITE_URL'):
            base_url = settings.SITE_URL
        else:
            base_url = "http://127.0.0.1:8000"
        
        return f"{base_url}/wallet/card-inscription-return/"
