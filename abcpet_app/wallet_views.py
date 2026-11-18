"""
Vistas para el sistema de monedero avanzado con Transbank
"""
import json
import logging
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET, require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.utils import timezone
from django.urls import reverse

from .models import (
    UserWallet, WalletTransaction, CreditPackage, 
    PromoCode, UserWalletExtended, TransbankConfig
)
from .wallet_forms import (
    CreditPurchaseForm, PromoCodeApplicationForm, 
    TransactionFilterForm, WalletSettingsForm
)
from .services import TransbankService, WalletService

logger = logging.getLogger(__name__)


@login_required
@require_GET
def wallet_balance_api(request):
    """API endpoint para obtener el balance actual del wallet"""
    try:
        wallet = UserWallet.objects.filter(user=request.user).order_by('id').first()
        if not wallet:
            wallet = UserWallet.objects.create(user=request.user, balance=Decimal('0'))
        
        return JsonResponse({
            'success': True,
            'balance': float(wallet.balance),
            'formatted_balance': f"${wallet.balance:,.0f}",
            'currency': 'CLP'
        })
    except Exception as e:
        logger.error(f"Error getting wallet balance for user {request.user.id}: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error al obtener el balance'
        }, status=500)


@login_required
def wallet_dashboard(request):
    """Dashboard de historial financiero - Pagos procesados con Transbank"""
    from abcpet_app.host_registration.models import SolicitudReserva
    from django.db.models import Sum, Count, Q
    from datetime import datetime, timedelta
    from django.utils import timezone
    
    user = request.user
    
    # Obtener todas las reservas pagadas del usuario (estado aceptada)
    reservas_pagadas = SolicitudReserva.objects.filter(
        cliente=user,
        estado='aceptada',
        transbank_transaction_id__isnull=False
    ).order_by('-fecha_creacion')
    
    # Calcular estadísticas
    stats = reservas_pagadas.aggregate(
        total_pagado=Sum('precio_total'),
        total_transacciones=Count('id')
    )
    
    # Transacciones este mes
    inicio_mes = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    transacciones_mes = reservas_pagadas.filter(
        fecha_creacion__gte=inicio_mes
    ).count()
    
    # Último pago
    ultimo_pago = reservas_pagadas.first() if reservas_pagadas.exists() else None
    
    # Preparar datos de transacciones para el template
    transacciones = []
    for reserva in reservas_pagadas:
        transacciones.append({
            'transaction_id': reserva.transbank_transaction_id or reserva.numero_reserva,
            'fecha_pago': reserva.fecha_creacion,
            'monto': reserva.precio_total,
            'solicitud': reserva,
            'metodo_pago': 'Webpay Plus',
            'tipo_tarjeta': None,  # TODO: Guardar esto en el modelo si Transbank lo provee
            'ultimos_4_digitos': None,  # TODO: Guardar esto en el modelo
        })
    
    # Saldo disponible del monedero
    from abcpet_app.models import UserWallet
    wallet = UserWallet.objects.filter(user=user).first()
    saldo = wallet.balance if wallet else 0

    context = {
        'saldo': saldo,
        'total_pagado': stats['total_pagado'] or 0,
        'total_transacciones': stats['total_transacciones'] or 0,
        'transacciones_mes': transacciones_mes,
        'ultimo_pago': {
            'monto': ultimo_pago.precio_total,
            'fecha': ultimo_pago.fecha_creacion
        } if ultimo_pago else None,
        'transacciones': transacciones,
        'page_title': 'Historial Financiero',
    }

    return render(request, 'abcpet_app/app/monedero.html', context)


@login_required
def purchase_credits(request):
    """Vista para comprar créditos"""
    if request.method == 'POST':
        form = CreditPurchaseForm(user=request.user, data=request.POST)
        
        if form.is_valid():
            credit_package = form.cleaned_data.get('credit_package')
            custom_amount = form.cleaned_data.get('custom_amount')
            promo_code = form.cleaned_data.get('promo_code')
            
            # Crear pago con Transbank
            transbank_service = TransbankService()
            result = transbank_service.create_payment(
                user=request.user,
                credit_package=credit_package,
                custom_amount=custom_amount,
                promo_code=promo_code
            )
            
            if result['success']:
                # Redirigir a Transbank
                return redirect(result['payment_url'] + '?token_ws=' + result['token'])
            else:
                messages.error(request, f"Error al procesar el pago: {result['error']}")
        else:
            messages.error(request, "Por favor corrige los errores en el formulario")
    else:
        form = CreditPurchaseForm(user=request.user)
    
    # Obtener paquetes de créditos
    credit_packages = CreditPackage.objects.filter(is_active=True).order_by('display_order')
    
    context = {
        'form': form,
        'credit_packages': credit_packages,
        'page_title': 'Comprar Créditos',
    }
    
    return render(request, 'abcpet_app/app/recargar.html', context)


@csrf_exempt
def payment_return(request):
    """Vista de retorno desde Transbank"""
    token = request.GET.get('token_ws') or request.POST.get('token_ws')
    
    if not token:
        # Posible cancelación del usuario sin token
        messages.error(request, "Transacción cancelada o token no encontrado")
        logger.warning(f"Retorno de Transbank sin token - Posible cancelación de usuario")
        return render(request, 'wallet/payment_failed.html', {
            'error_message': 'La transacción fue cancelada',
            'page_title': 'Transacción Cancelada'
        })
    
    # Confirmar pago con Transbank
    transbank_service = TransbankService()
    result = transbank_service.confirm_payment(token)
    
    if result['success']:
        transaction = result['transaction']
        
        # Obtener el usuario de la transacción (no del request)
        transaction_user = transaction.user
        
        # Si el usuario actual no está autenticado, pero tenemos la transacción válida
        if not request.user.is_authenticated:
            # Logear al usuario automáticamente usando la transacción
            from django.contrib.auth import login
            # Especificar el backend explícitamente para evitar errores
            login(request, transaction_user, backend='django.contrib.auth.backends.ModelBackend')
            logger.info(f"Usuario {transaction_user.email} re-autenticado después del pago exitoso")
        
        # Verificar si es un pago de reserva
        is_booking_payment = transaction.transaction_type == 'booking_payment'
        
        if is_booking_payment and transaction.metadata:
            # Es un pago de reserva - actualizar estado de la solicitud
            from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud
            
            reserva_id = transaction.metadata.get('reserva_id')
            if reserva_id:
                try:
                    solicitud = SolicitudReserva.objects.get(id=reserva_id)
                    
                    # Actualizar estado de la reserva a 'aceptada' (pago completado)
                    solicitud.estado = 'aceptada'
                    solicitud.confirmada_por_cliente = True
                    solicitud.fecha_confirmacion_cliente = timezone.now()
                    solicitud.save()
                    
                    # Obtener detalles de la transacción Transbank
                    transbank_data = transaction.transbank_response or {}
                    card_number = transbank_data.get('card_detail', {}).get('card_number', 'N/A')
                    payment_type = transbank_data.get('payment_type_code', '')
                    
                    # Determinar tipo de tarjeta
                    if payment_type == 'VD':
                        card_type = '💳 Visa Débito'
                    elif payment_type == 'VN':
                        card_type = '💳 Visa Crédito'
                    elif payment_type == 'MC':
                        card_type = '💳 Mastercard Crédito'
                    elif payment_type == 'MD':
                        card_type = '💳 Mastercard Débito'
                    else:
                        card_type = '💳 Tarjeta'
                    
                    # Determinar si usó créditos (si el monto en CLP es menor al precio total)
                    precio_total = solicitud.precio_total or transaction.amount_clp
                    uso_creditos = transaction.metadata.get('credits_used', 0) > 0
                    creditos_texto = f"\n💰 **Créditos utilizados:** {int(transaction.metadata.get('credits_used', 0)):,} CLP" if uso_creditos else ""
                    
                    # Crear mensaje automático mejorado
                    mensaje_pago = f"""🎉 **¡PAGO CONFIRMADO EXITOSAMENTE!** 🎉

Tu reserva ha sido procesada y confirmada completamente.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 **DETALLES DE LA RESERVA**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔢 **Número de Reserva:** `{solicitud.numero_reserva}`
💵 **Monto Total Pagado:** ${int(transaction.amount_clp):,} CLP{creditos_texto}
📅 **Fecha de Pago:** {timezone.now().strftime('%d/%m/%Y a las %H:%M')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💳 **INFORMACIÓN DE PAGO**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{card_type}
🔒 **Tarjeta terminada en:** {card_number}
🏦 **Método:** Webpay Plus (Transbank)
✅ **Estado:** Aprobado
🆔 **ID Transacción:** `{transaction.transaction_id}`
📝 **Orden de Compra:** `{transaction.transbank_buy_order or 'N/A'}`

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✨ **Tu reserva está 100% confirmada**
¡Nos vemos pronto para cuidar a tu mascota! 🐕🐈💙

¿Necesitas coordinar algo? ¡Escríbeme por aquí! 💬"""
                    
                    MensajeSolicitud.objects.create(
                        solicitud=solicitud,
                        remitente=transaction_user,
                        contenido=mensaje_pago
                    )
                    
                    messages.success(
                        request, 
                        f"¡Pago exitoso! Tu reserva #{solicitud.numero_reserva} está confirmada"
                    )
                    
                    logger.info(f"Pago de reserva exitoso: Reserva #{solicitud.numero_reserva}, Usuario {transaction_user.email}")
                    
                    # Redirigir al detalle de la reserva
                    return redirect('detalle_reserva', solicitud_id=solicitud.id)
                    
                except SolicitudReserva.DoesNotExist:
                    logger.error(f"No se encontró la reserva {reserva_id} para la transacción {transaction.transaction_id}")
        
        # Si no es pago de reserva, es compra de créditos
        messages.success(
            request, 
            f"¡Pago exitoso! Se agregaron {transaction.credits_amount} créditos a tu monedero"
        )
        
        # Log de éxito usando el usuario de la transacción
        logger.info(f"Pago exitoso para usuario {transaction_user.email}, transacción {transaction.transaction_id}")
        
        return render(request, 'wallet/payment_success.html', {
            'transaction': transaction,
            'page_title': 'Pago Exitoso'
        })
    else:
        # Determinar si fue cancelado o fallido
        transaction = result.get('transaction')
        if transaction and transaction.status == 'cancelled':
            messages.warning(request, "La transacción fue cancelada por el usuario")
            logger.info(f"Transacción cancelada por el usuario: {transaction.transaction_id}, Token: {token}")
            return render(request, 'wallet/payment_cancelled.html', {
                'transaction': transaction,
                'page_title': 'Transacción Cancelada'
            })
        else:
            messages.error(request, result.get('message', 'Error al procesar el pago'))
            logger.warning(f"Pago fallido para token {token}: {result.get('error', 'Unknown')}")
            return render(request, 'wallet/payment_failed.html', {
                'error_message': result.get('message', 'Error al procesar el pago'),
                'transaction': transaction,
                'page_title': 'Error en el Pago'
            })


@login_required
@require_POST
def apply_promo_code(request):
    """Vista AJAX para aplicar códigos promocionales"""
    form = PromoCodeApplicationForm(user=request.user, data=request.POST)
    
    if form.is_valid():
        promo_code = form.cleaned_data['promo_code']
        
        return JsonResponse({
            'success': True,
            'promo_code': {
                'code': promo_code.code,
                'description': promo_code.description,
                'discount_type': promo_code.get_discount_type_display(),
                'discount_value': float(promo_code.discount_value),
                'min_purchase': float(promo_code.min_purchase_amount)
            }
        })
    else:
        errors = form.errors.get('promo_code', ['Código promocional inválido'])
        return JsonResponse({
            'success': False,
            'error': errors[0] if errors else 'Error desconocido'
        })


@login_required
def transaction_history(request):
    """Vista del historial de transacciones"""
    user = request.user
    
    # Filtros
    filter_form = TransactionFilterForm(request.GET)
    # MOSTRAR TRANSACCIONES CON CRÉDITOS ASIGNADOS (EXITOSAS)
    transactions = WalletTransaction.objects.filter(
        user=user,
        credits_amount__gt=0  # Solo transacciones que agregaron créditos exitosamente
    )
    
    if filter_form.is_valid():
        transaction_type = filter_form.cleaned_data.get('transaction_type')
        status = filter_form.cleaned_data.get('status')
        date_from = filter_form.cleaned_data.get('date_from')
        date_to = filter_form.cleaned_data.get('date_to')
        
        if transaction_type:
            transactions = transactions.filter(transaction_type=transaction_type)
        if status:
            transactions = transactions.filter(status=status)
        if date_from:
            transactions = transactions.filter(created_at__date__gte=date_from)
        if date_to:
            transactions = transactions.filter(created_at__date__lte=date_to)
    
    transactions = transactions.order_by('-created_at')
    
    # Paginación
    paginator = Paginator(transactions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estadísticas del período - TRANSACCIONES CON CRÉDITOS ASIGNADOS
    period_stats = transactions.filter(credits_amount__gt=0).aggregate(
        total_spent=Sum('amount_clp'),
        total_credits=Sum('credits_amount')
    )
    
    context = {
        'page_obj': page_obj,
        'filter_form': filter_form,
        'period_stats': period_stats,
        'page_title': 'Historial de Transacciones',
    }
    
    return render(request, 'wallet/transaction_history.html', context)


@login_required
def wallet_settings(request):
    """Vista de configuraciones del monedero"""
    user = request.user
    
    # Obtener configuraciones actuales
    wallet_extended = UserWalletExtended.objects.filter(user=user).first()
    if not wallet_extended:
        wallet_extended = UserWalletExtended.objects.create(
            user=user,
            auto_recharge_enabled=False,
            auto_recharge_threshold=Decimal('10.00'),
            auto_recharge_amount=Decimal('50.00'),
            low_balance_notifications=True,
            transaction_notifications=True,
        )
    
    if request.method == 'POST':
        form = WalletSettingsForm(request.POST)
        
        if form.is_valid():
            # Actualizar configuraciones
            wallet_extended.auto_recharge_enabled = form.cleaned_data['auto_recharge_enabled']
            wallet_extended.auto_recharge_threshold = form.cleaned_data['auto_recharge_threshold']
            wallet_extended.auto_recharge_amount = form.cleaned_data['auto_recharge_amount']
            wallet_extended.low_balance_notifications = form.cleaned_data['low_balance_notifications']
            wallet_extended.transaction_notifications = form.cleaned_data['transaction_notifications']
            wallet_extended.save()
            
            messages.success(request, "Configuraciones guardadas exitosamente")
            return redirect('wallet:settings')
    else:
        form = WalletSettingsForm(initial={
            'auto_recharge_enabled': wallet_extended.auto_recharge_enabled,
            'auto_recharge_threshold': wallet_extended.auto_recharge_threshold,
            'auto_recharge_amount': wallet_extended.auto_recharge_amount,
            'low_balance_notifications': wallet_extended.low_balance_notifications,
            'transaction_notifications': wallet_extended.transaction_notifications,
        })
    
    context = {
        'form': form,
        'wallet_extended': wallet_extended,
        'page_title': 'Configuraciones del Monedero',
    }
    
    return render(request, 'wallet/settings.html', context)


@login_required
def transaction_detail(request, transaction_id):
    """Vista de detalle de una transacción con logs de seguridad y reporte de Transbank"""
    transaction = get_object_or_404(
        WalletTransaction,
        transaction_id=transaction_id,
        user=request.user
    )
    
    # REPORTE COMPLETO DE TRANSBANK
    transbank_report = {}
    if transaction.transbank_response:
        transbank_report = {
            'token': transaction.transbank_token or 'N/A',  # TOKEN TRANSBANK
            'vci': transaction.transbank_response.get('vci', 'N/A'),  # Verification Code Indicator
            'status': transaction.transbank_response.get('status', 'N/A'),
            'authorization_code': transaction.transbank_response.get('authorization_code', 'N/A'),
            'response_code': transaction.transbank_response.get('response_code', 'N/A'),
            'payment_type_code': transaction.transbank_response.get('payment_type_code', 'N/A'),
            'accounting_date': transaction.transbank_response.get('accounting_date', 'N/A'),
            'transaction_date': transaction.transbank_response.get('transaction_date', 'N/A'),
            'amount': transaction.transbank_response.get('amount', 'N/A'),
            'buy_order': transaction.transbank_response.get('buy_order', 'N/A'),
            'session_id': transaction.transbank_response.get('session_id', 'N/A'),
            'installments_number': transaction.transbank_response.get('installments_number', 0),
            'installments_amount': transaction.transbank_response.get('installments_amount', 0),
            'card_detail': transaction.transbank_response.get('card_detail', {}),
            'balance': transaction.transbank_response.get('balance', 'N/A'),
            'prepaid_balance': transaction.transbank_response.get('prepaid_balance', 'N/A')
        }
    elif transaction.transbank_token:
        # Si no hay respuesta de Transbank pero sí hay token (transacción fallida/cancelada)
        transbank_report = {
            'token': transaction.transbank_token,
            'status': 'FALLIDA/CANCELADA',
            'vci': 'N/A',
            'authorization_code': 'N/A',
            'response_code': 'N/A',
            'payment_type_code': 'N/A',
            'accounting_date': 'N/A',
            'transaction_date': 'N/A',
            'amount': 'N/A',
            'buy_order': transaction.transbank_buy_order or 'N/A',
            'session_id': transaction.transbank_session_id or 'N/A',
            'installments_number': 0,
            'installments_amount': 0,
            'card_detail': {},
            'balance': 'N/A',
            'prepaid_balance': 'N/A'
        }
    
    # Logs de seguridad de la transacción
    security_logs = []
    if transaction.metadata:
        # Extraer información de seguridad de Transbank
        metadata = transaction.metadata
        
        if 'card_detail' in metadata:
            card_info = metadata['card_detail']
            card_number = card_info.get('card_number', 'N/A')
            security_logs.append({
                'timestamp': transaction.created_at,
                'event': 'Método de Pago Autorizado',
                'details': f"Tarjeta terminada en {card_number[-4:] if len(str(card_number)) >= 4 else card_number}",
                'type': 'security'
            })
        
        if 'transbank_response' in metadata:
            tb_response = metadata['transbank_response']
            security_logs.append({
                'timestamp': transaction.created_at,
                'event': 'Respuesta Transbank',
                'details': f"Código autorización: {tb_response.get('authorization_code', 'N/A')} | Response: {tb_response.get('response_code', 'N/A')}",
                'type': 'payment'
            })
        
        if 'session_info' in metadata:
            session_info = metadata['session_info']
            security_logs.append({
                'timestamp': transaction.created_at,
                'event': 'Información de Sesión',
                'details': f"Estado: {session_info.get('response_status', 'N/A')} | Tipo pago: {session_info.get('payment_type', 'N/A')}",
                'type': 'security'
            })
    
    # Agregar log del token de Transbank (SIEMPRE presente)
    if transaction.transbank_token:
        security_logs.append({
            'timestamp': transaction.created_at,
            'event': 'Token Transbank Generado',
            'details': f'Token: {transaction.transbank_token}',
            'type': 'security'
        })
    
    # Agregar logs básicos de la transacción
    security_logs.extend([
        {
            'timestamp': transaction.created_at,
            'event': 'Transacción Iniciada',
            'details': f'Usuario {transaction.user.email} inició transacción por ${transaction.amount_clp}',
            'type': 'system'
        }
    ])
    
    if transaction.status == 'completed':
        security_logs.append({
            'timestamp': transaction.updated_at,
            'event': 'Transacción Completada',
            'details': f'Créditos agregados: {transaction.credits_amount} | Saldo actualizado exitosamente',
            'type': 'system'
        })
    elif transaction.status == 'failed':
        # Información específica de fallo
        failure_info = {}
        if transaction.metadata and 'failure_info' in transaction.metadata:
            failure_info = transaction.metadata['failure_info']
        
        reason = failure_info.get('reason', 'La transacción no pudo completarse')
        response_code = failure_info.get('response_code', 'N/A')
        
        security_logs.append({
            'timestamp': transaction.updated_at,
            'event': 'Transacción Fallida',
            'details': f'{reason} | Token: {transaction.transbank_token or "N/A"} | Código: {response_code}',
            'type': 'error'
        })
    elif transaction.status == 'cancelled':
        # Información específica de cancelación
        cancellation_info = {}
        if transaction.metadata and 'cancellation_info' in transaction.metadata:
            cancellation_info = transaction.metadata['cancellation_info']
        
        reason = cancellation_info.get('reason', 'Usuario canceló la transacción en Webpay')
        response_code = cancellation_info.get('response_code', 'N/A')
        
        security_logs.append({
            'timestamp': transaction.updated_at,
            'event': 'Transacción Cancelada',
            'details': f'{reason} | Token: {transaction.transbank_token or "N/A"} | Código: {response_code}',
            'type': 'warning'
        })
    
    # Ordenar logs por timestamp
    security_logs.sort(key=lambda x: x['timestamp'])
    
    context = {
        'transaction': transaction,
        'transbank_report': transbank_report,
        'security_logs': security_logs,
        'page_title': f'Transacción {transaction.transaction_id}',
    }
    
    return render(request, 'wallet/transaction_detail.html', context)


@login_required
def check_balance(request):
    """Vista AJAX para verificar saldo"""
    balance = WalletService.get_user_balance(request.user)
    
    return JsonResponse({
        'balance': float(balance),
        'formatted_balance': f"{balance:,.2f}"
    })


@require_GET
def get_package_info(request, package_id):
    """Vista AJAX para obtener información de un paquete"""
    try:
        package = CreditPackage.objects.get(id=package_id, is_active=True)
        
        return JsonResponse({
            'success': True,
            'package': {
                'id': package.id,
                'name': package.name,
                'description': package.description,
                'credits_amount': float(package.credits_amount),
                'bonus_credits': float(package.bonus_credits),
                'total_credits': float(package.total_credits),
                'price_clp': float(package.price_clp),
                'value_per_credit': float(package.value_per_credit),
                'is_popular': package.is_popular,
                'badge_text': package.badge_text,
            }
        })
    except CreditPackage.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Paquete no encontrado'
        })


# Vista de compatibilidad con el sistema existente
@login_required
def user_wallet(request):
    """Vista de compatibilidad con el template existente"""
    return wallet_dashboard(request)


@login_required
@require_http_methods(["POST"])
def refund_transaction(request, transaction_id):
    """Vista para anular una transacción"""
    try:
        transaction = get_object_or_404(
            WalletTransaction,
            transaction_id=transaction_id,
            user=request.user
        )
        
        # Verificar que es una transacción anulable
        if transaction.status != 'completed':
            return JsonResponse({
                'success': False,
                'error': 'Solo se pueden anular transacciones completadas'
            })
        
        # Verificar que la transacción no sea muy antigua (ejemplo: 30 días)
        if (timezone.now() - transaction.created_at).days > 30:
            return JsonResponse({
                'success': False,
                'error': 'No se pueden anular transacciones de más de 30 días'
            })
        
        # Procesar anulación
        transbank_service = TransbankService()
        result = transbank_service.refund_transaction(transaction)
        
        if result['success']:
            logger.info(f"Anulación exitosa para transacción {transaction_id} por usuario {request.user.email}")
            return JsonResponse({
                'success': True,
                'message': 'Transacción anulada exitosamente',
                'transaction_id': transaction_id
            })
        else:
            logger.warning(f"Error en anulación para transacción {transaction_id}: {result.get('error')}")
            return JsonResponse({
                'success': False,
                'error': result.get('error', 'Error al procesar anulación')
            })
            
    except Exception as e:
        logger.error(f"Error en vista de anulación: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno del servidor'
        })


@login_required
def transaction_status(request, transaction_id):
    """Vista para consultar estado de transacción en Transbank"""
    try:
        transaction = get_object_or_404(
            WalletTransaction,
            transaction_id=transaction_id,
            user=request.user
        )
        
        # Solo consultar estado si tiene token de Transbank
        if not transaction.transbank_token:
            return JsonResponse({
                'success': False,
                'error': 'Transacción sin token de Transbank'
            })
        
        transbank_service = TransbankService()
        result = transbank_service.get_transaction_status(transaction)
        
        if result['success']:
            return JsonResponse({
                'success': True,
                'transaction_id': transaction_id,
                'status_data': result['status_data']
            })
        else:
            return JsonResponse({
                'success': False,
                'error': result.get('error', 'Error al consultar estado')
            })
            
    except Exception as e:
        logger.error(f"Error consultando estado: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Error interno del servidor'
        })
