"""
URLs específicas para el sistema de monedero avanzado
"""
from django.urls import path
from . import wallet_views

app_name = 'wallet'

urlpatterns = [
    # Dashboard principal del monedero
    path('', wallet_views.wallet_dashboard, name='dashboard'),
    
    # Compra de créditos
    path('purchase/', wallet_views.purchase_credits, name='purchase_credits'),
    path('purchase-credits/', wallet_views.purchase_credits, name='purchase_credits_alt'),
    
    # Retorno de Transbank
    path('payment-return/', wallet_views.payment_return, name='payment_return'),
    
    # Códigos promocionales
    path('apply-promo/', wallet_views.apply_promo_code, name='apply_promo_code'),
    
    # Historial de transacciones
    path('transactions/', wallet_views.transaction_history, name='transaction_history'),
    path('transaction/<str:transaction_id>/', wallet_views.transaction_detail, name='transaction_detail'),
    
    # Configuraciones
    path('settings/', wallet_views.wallet_settings, name='settings'),
    
    # APIs AJAX
    path('api/balance/', wallet_views.check_balance, name='check_balance'),
    path('api/package/<int:package_id>/', wallet_views.get_package_info, name='get_package_info'),
    
    # Compatibilidad con sistema existente
    path('user-wallet/', wallet_views.user_wallet, name='user_wallet'),
]
