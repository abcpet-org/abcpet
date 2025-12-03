"""
Formularios para el sistema de monedero avanzado
"""
from django import forms
from decimal import Decimal
from .models import PromoCode, CreditPackage, WalletTransaction
from .services import WalletService


class CreditPurchaseForm(forms.Form):
    """Formulario para compra de créditos"""
    credit_package = forms.ModelChoiceField(
        queryset=CreditPackage.objects.filter(is_active=True),
        widget=forms.RadioSelect(attrs={'class': 'package-selector'}),
        label="Selecciona un paquete de créditos",
        required=False  # Ahora es opcional porque se puede usar custom_amount
    )
    custom_amount = forms.IntegerField(
        required=False,
        min_value=50,
        widget=forms.NumberInput(attrs={
            'placeholder': '50000',
            'class': 'form-control',
            'step': '50'
        }),
        label="Monto personalizado"
    )
    promo_code = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Código promocional (opcional)',
            'class': 'form-control'
        }),
        label="Código promocional"
    )
    
    def __init__(self, user=None, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        
        # Personalizar el widget de paquetes
        self.fields['credit_package'].widget.attrs.update({
            'class': 'package-radio'
        })
    
    def clean(self):
        """Validación global del formulario"""
        cleaned_data = super().clean()
        credit_package = cleaned_data.get('credit_package')
        custom_amount = cleaned_data.get('custom_amount')
        
        # Debe haber al menos uno: paquete o monto personalizado
        if not credit_package and not custom_amount:
            raise forms.ValidationError(
                "Debes seleccionar un paquete o ingresar un monto personalizado"
            )
        
        # Si hay ambos, dar prioridad al custom_amount
        if custom_amount and credit_package:
            cleaned_data['credit_package'] = None
            
        return cleaned_data
    
    def clean_promo_code(self):
        """Valida el código promocional"""
        code = self.cleaned_data.get('promo_code')
        if code:
            code = code.upper().strip()
            if self.user:
                valid, result = WalletService.validate_promo_code(code, self.user)
                if not valid:
                    raise forms.ValidationError(result)
                return result  # Retorna el objeto PromoCode
        return None


class PromoCodeApplicationForm(forms.Form):
    """Formulario para aplicar códigos promocionales"""
    promo_code = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'placeholder': 'Ingresa tu código promocional',
            'class': 'form-control promo-input',
            'autocomplete': 'off'
        }),
        label=""
    )
    
    def __init__(self, user=None, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
    
    def clean_promo_code(self):
        """Valida el código promocional"""
        code = self.cleaned_data.get('promo_code')
        if code:
            code = code.upper().strip()
            if self.user:
                valid, result = WalletService.validate_promo_code(code, self.user)
                if not valid:
                    raise forms.ValidationError(result)
                return result
        return None


class TransactionFilterForm(forms.Form):
    """Formulario para filtrar transacciones"""
    TRANSACTION_TYPE_CHOICES = [
        ('', 'Todos los tipos'),
        ('credit_purchase', 'Compra de Créditos'),
        ('booking_payment', 'Pago de Reserva'),
        ('refund', 'Reembolso'),
        ('admin_adjustment', 'Ajuste Administrativo'),
        ('bonus', 'Bonificación'),
        ('promo_code', 'Código Promocional'),
    ]
    
    STATUS_CHOICES = [
        ('', 'Todos los estados'),
        ('pending', 'Pendiente'),
        ('processing', 'Procesando'),
        ('completed', 'Completada'),
        ('failed', 'Fallida'),
        ('cancelled', 'Cancelada'),
        ('refunded', 'Reembolsada'),
    ]
    
    transaction_type = forms.ChoiceField(
        choices=TRANSACTION_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )


class AdminCreditAdjustmentForm(forms.Form):
    """Formulario para ajustes administrativos de créditos"""
    ADJUSTMENT_TYPE_CHOICES = [
        ('add', 'Agregar Créditos'),
        ('deduct', 'Deducir Créditos'),
    ]
    
    adjustment_type = forms.ChoiceField(
        choices=ADJUSTMENT_TYPE_CHOICES,
        widget=forms.RadioSelect,
        label="Tipo de Ajuste"
    )
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Cantidad de créditos',
            'step': '0.01'
        }),
        label="Cantidad"
    )
    reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Razón del ajuste...'
        }),
        label="Razón"
    )
    notify_user = forms.BooleanField(
        required=False,
        initial=True,
        label="Notificar al usuario"
    )


class WalletSettingsForm(forms.Form):
    """Formulario para configuraciones del monedero"""
    auto_recharge_enabled = forms.BooleanField(
        required=False,
        label="Activar recarga automática",
        help_text="Se recargará automáticamente cuando el saldo sea bajo"
    )
    auto_recharge_threshold = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('1.00'),
        max_value=Decimal('100.00'),
        initial=Decimal('10.00'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01'
        }),
        label="Umbral de recarga (créditos)"
    )
    auto_recharge_amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('10.00'),
        max_value=Decimal('500.00'),
        initial=Decimal('50.00'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01'
        }),
        label="Cantidad a recargar (créditos)"
    )
    low_balance_notifications = forms.BooleanField(
        required=False,
        initial=True,
        label="Notificaciones de saldo bajo"
    )
    transaction_notifications = forms.BooleanField(
        required=False,
        initial=True,
        label="Notificaciones de transacciones"
    )


class PaymentMethodForm(forms.Form):
    """Formulario para seleccionar método de pago"""
    PAYMENT_METHOD_CHOICES = [
        ('transbank', 'Tarjeta de Crédito/Débito (Transbank)'),
        ('transfer', 'Transferencia Bancaria'),
    ]
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'payment-method-radio'}),
        label="Método de Pago"
    )
    
    # Campos adicionales para transferencia
    bank_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre del banco'
        }),
        label="Banco"
    )
    transfer_amount = forms.DecimalField(
        max_digits=10,
        decimal_places=0,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Monto transferido'
        }),
        label="Monto transferido"
    )
    transfer_reference = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Número de referencia'
        }),
        label="Número de referencia"
    )
    
    def clean(self):
        cleaned_data = super().clean()
        payment_method = cleaned_data.get('payment_method')
        
        if payment_method == 'transfer':
            bank_name = cleaned_data.get('bank_name')
            transfer_amount = cleaned_data.get('transfer_amount')
            transfer_reference = cleaned_data.get('transfer_reference')
            
            if not bank_name:
                raise forms.ValidationError("El nombre del banco es requerido para transferencias")
            if not transfer_amount:
                raise forms.ValidationError("El monto transferido es requerido")
            if not transfer_reference:
                raise forms.ValidationError("El número de referencia es requerido")
        
        return cleaned_data
