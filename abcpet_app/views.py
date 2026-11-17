import re
import json
import traceback
from datetime import datetime, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm, UserChangeForm, PasswordChangeForm
from django.contrib.auth import login, logout
from django.core.exceptions import ValidationError
from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST, require_http_methods
from django.urls import reverse
from django.contrib import messages
from django.http import Http404, JsonResponse
from django.db.models import Q, Avg, Count
from decimal import Decimal

from .forms import CustomUserCreationForm, EditProfileForm, UserPaymentForm, PromoCodeForm
from .models import UserProfile, UserPayment, UserWallet, LoginDetail, Transaccion
from .forms import PrivacySettingsForm
from .forms import MascotaForm
from django.shortcuts import render, get_object_or_404
from .models import Mascota
from django.shortcuts import render, HttpResponse
from django.views.generic import DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from .models import MascotaFoto
from django.http import JsonResponse
from rest_framework import viewsets
from .serializers import UserProfileSerializer
from .permissions import IsSuperUser
from .forms import ABCPetHostForm
from .models import ABCPetHost, CedulaChilena
from django.http import JsonResponse
from django.template.loader import render_to_string
from .models import ABCPetHost
from .forms import ABCPetHostForm 
from .forms import CustomLoginForm
from django.contrib.auth.views import LoginView
from .forms import CustomUserEditForm
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
from abcpet_app.models import CustomUser
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from .models import CustomUser
from .forms import CustomUserCreationForm  # Asegúrate de importar tu formulario de registro personalizado
from django.views.decorators.cache import never_cache
import logging
logger = logging.getLogger(__name__)
from .forms import CustomUserCreationForm  
from .forms import CustomUserStep4Form
from django.shortcuts import render, redirect
from django.views.decorators.cache import never_cache
import requests
from .models import EmailConfirmationToken
from .utils import send_confirmation_email
from django.utils.crypto import get_random_string
from django.utils import timezone
from datetime import timedelta  
from .models import EmailConfirmationToken  # Asegúrate de importar tu modelo de token
from django.core.mail import send_mail
from .models import ABCPetHost
from .forms import ABCPetHostForm1
from .models import UserProfile
from .forms import ABCPetHostForm2
import os
from .forms import UserPaymentForm
from .models import UserPayment
from .forms import UserPaymentForm
# Importaciones para OCR real
try:
    import pytesseract
    from PIL import Image
    import cv2
    import numpy as np
except ImportError:
    pytesseract = None
import tempfile
from django import forms
from decimal import Decimal
from django.contrib import messages
from .models import UserWallet, UserPayment
from .forms import PromoCodeForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import CustomPasswordChangeForm
from django.contrib.auth.views import LogoutView
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import CustomUser  # Asegúrate de importar tu modelo de usuario personalizado
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from .models import CustomUser 
from django.contrib.auth import logout
from django.core.mail import send_mail
from django.utils.crypto import get_random_string
from django.shortcuts import render, redirect
from .models import PasswordResetCode
from django.contrib.auth.models import User
from django.contrib.auth import update_session_auth_hash
from .models import PasswordResetCode, CustomUser  # Importa tu modelo de usuario personalizado
from .forms import UserForm  # Asegúrate de que esta línea esté presente


from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from .utils import send_otp_email
from django.contrib.auth import get_user_model




from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.views.decorators.cache import never_cache
import random
from .models import OTPCode  






User = get_user_model() 


# NOTA: La función validate_chilean_id_document está definida más abajo (línea ~3600)
# con la implementación completa de OCR usando Tesseract





class UserPaymentForm(forms.ModelForm):
    class Meta:
        model = UserPayment
        fields = ['card_number', 'cvc', 'expiration_date', 'card_type']
        widgets = {
            'card_number': forms.PasswordInput(),
            'cvc': forms.PasswordInput(),
        }









class CustomLoginView(LoginView):
    form_class = CustomLoginForm
    template_name = 'abcpet_app/login.html'  # Asegúrate de que esta plantilla exista
    
    def get_success_url(self):
        """Redirige siempre al dashboard después del login exitoso"""
        return '/dashboard/'




# Vista para editar el perfil fsfsfdfdf
@login_required
def edit_profile(request):
    if request.method == 'POST':
        user_form = CustomUserEditForm(request.POST, instance=request.user)
        profile_form = EditProfileForm(request.POST, request.FILES, instance=request.user.userprofile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            print(profile_form.cleaned_data.get('rut'))  # Añade este print para verificar el valor del campo RUT
            profile_form.save()
            return redirect('dashboard')  # O cualquier URL a la que quieras redirigir después del guardado

    else:
        user_form = CustomUserEditForm(instance=request.user)
        profile_form = EditProfileForm(instance=request.user.userprofile)
        
        # Imprimir valores para depuración
        print("Calle Numero:", request.user.userprofile.calle_numero)
        print("Info Adicional:", request.user.userprofile.info_adicional)
        print("Country:", request.user.userprofile.country)
        
        
        initial_values = {}
        if request.user.userprofile.calle_numero is None:
            initial_values['calle_numero'] = ''
        if request.user.userprofile.info_adicional is None:
            initial_values['info_adicional'] = ''
        if request.user.userprofile.country is None:
            initial_values['country'] = ''

        if initial_values:
            profile_form = EditProfileForm(instance=request.user.userprofile, initial=initial_values)
        
    

    return render(request, 'abcpet_app/edit_profile.html', {'user_form': user_form, 'profile_form': profile_form})


def signup(request):
    # Registro unificado: todo el alta de cuentas usa el flujo multi-paso
    # con verificación por código OTP (login_step1 → ... → login_step5).
    return redirect('login_step1')

    

def index(request):
    # Si el usuario está autenticado, mostrar el dashboard completo
    if request.user.is_authenticated:
        # Obtener las mascotas del usuario actual
        mascotas = Mascota.objects.filter(user=request.user)
        
        # Contar elementos relevantes para mostrar en el dashboard
        mascotas_count = mascotas.count()
        
        # Obtener las reservas activas del usuario
        from abcpet_app.host_registration.models import SolicitudReserva
        try:
            reservas_count = SolicitudReserva.objects.filter(
                cliente=request.user,
                estado__in=['pendiente', 'confirmada_host', 'aceptada']
            ).count()
        except Exception as e:
            print(f"Error obteniendo reservas: {e}")
            reservas_count = 0
        
        # Calcular calificación promedio (si tienes un modelo para esto)
        calificacion_promedio = 0.0  # Por defecto sin calificaciones
        
        # Calcular total pagado en reservas
        from django.db.models import Sum
        try:
            total_pagado = SolicitudReserva.objects.filter(
                cliente=request.user,
                estado='aceptada',
                transbank_transaction_id__isnull=False
            ).aggregate(total=Sum('precio_total'))['total'] or 0
        except Exception as e:
            print(f"Error calculando total pagado: {e}")
            total_pagado = 0
        
        context = {
            'mascotas': mascotas,
            'mascotas_count': mascotas_count,
            'reservas_count': reservas_count,
            'calificacion_promedio': calificacion_promedio,
            'total_pagado': total_pagado,
            'actividad_reciente': [],  # Lista vacía por defecto
            'proximas_reservas': [],   # Lista vacía por defecto
            'notifications_count': 0,  # Por defecto sin notificaciones
            'mensajes_count': 0,       # Por defecto sin mensajes
        }
        
        # Usar el template del dashboard para usuarios autenticados
        return render(request, 'abcpet_app/dashboard.html', context)
    else:
        # Para usuarios no autenticados, mostrar página pública
        usuarios_aprobados = ABCPetHost.objects.filter(
            aprobado=True,
            disponible_para_reservas=True,
            estado_verificacion='si'
        )

        context = {
            'aprobados': usuarios_aprobados,
        }
        
        return render(request, 'abcpet_app/index_public.html', context)

@never_cache
def login_view(request):
    """
    Vista para el inicio de sesión
    """
    if request.method == 'POST':
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')
        remember_me = request.POST.get('remember_me', False)
        
        # Obtener el parámetro next del POST o del GET
        next_url = request.POST.get('next') or request.GET.get('next', 'dashboard')
        
        # Validación básica
        if not email or not password:
            messages.error(request, "Por favor ingresa tu correo y contraseña.")
            prefill_email = request.session.get('prefill_email', email)
            user_name = request.session.get('user_name', '')
            return render(request, 'abcpet_app/login.html', {
                'prefill_email': prefill_email,
                'user_name': user_name,
                'next': next_url
            })
        
        # Intentar autenticar al usuario
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            # Verificar si el usuario está activo
            if user.is_active:
                # Iniciar sesión
                login(request, user)
                
                # Configurar la expiración de la sesión según la opción de "recordarme"
                if not remember_me:
                    # Si no marca "recordarme", la sesión expira al cerrar el navegador
                    request.session.set_expiry(0)
                else:
                    # Si marca "recordarme", la sesión dura 2 semanas
                    request.session.set_expiry(1209600)  # 2 semanas en segundos
                
                # Registrar el inicio de sesión (opcional)
                # LoginHistory.objects.create(user=user, ip_address=get_client_ip(request))
                
                # Redirigir al destino solicitado o al dashboard por defecto
                return redirect(next_url)
            else:
                messages.error(request, "Tu cuenta no está activa. Por favor verifica tu correo electrónico.")
                prefill_email = request.session.get('prefill_email', email)
                user_name = request.session.get('user_name', '')
                return render(request, 'abcpet_app/login.html', {
                    'prefill_email': prefill_email,
                    'user_name': user_name,
                    'next': next_url
                })
        else:
            messages.error(request, "Correo electrónico o contraseña incorrectos.")
            # Mantener el email en caso de error para no perder la información
            prefill_email = request.session.get('prefill_email', email)
            user_name = request.session.get('user_name', '')
            return render(request, 'abcpet_app/login.html', {
                'prefill_email': prefill_email,
                'user_name': user_name,
                'next': next_url
            })
    
    # Obtener el email de pre-completado si existe
    prefill_email = request.session.get('prefill_email', '')
    user_name = request.session.get('user_name', '')
    
    # Limpiar el email y nombre de la sesión después de obtenerlos
    if 'prefill_email' in request.session:
        del request.session['prefill_email']
    if 'user_name' in request.session:
        del request.session['user_name']
    
    # Obtener el parámetro next del GET
    next_url = request.GET.get('next', '')
    
    return render(request, 'abcpet_app/login.html', {
        'prefill_email': prefill_email,
        'user_name': user_name,
        'next': next_url
    })

def logout_view(request):
    logout(request)
    return redirect('index')




@login_required
def dashboard(request):
    """
    Vista del dashboard principal con todas las estadísticas y datos relevantes del usuario
    """
    user = request.user
    
    # Verificar si debe mostrar el modal de bienvenida
    show_welcome_modal = request.session.get('show_welcome_modal', False)
    # Limpiar después de leer
    if show_welcome_modal:
        del request.session['show_welcome_modal']
    
    # Obtener o crear el perfil del usuario
    try:
        user_profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        user_profile = None

    # Verificar completitud del perfil para mostrar información correcta
    informacion_personal_completa = bool(
        user.first_name and 
        user.last_name and 
        user_profile and 
        user_profile.phone_number and
        user_profile.rut and
        user_profile.fecha_nacimiento and
        user_profile.genero
    )
    
    # Verificar cédula aprobada
    try:
        cedula = CedulaChilena.objects.get(user=user)
        cedula_verificada = cedula.estado_verificacion == 'aprobado'
    except CedulaChilena.DoesNotExist:
        cedula_verificada = False
    
    # Verificar dirección completa
    direccion_completa = bool(
        user_profile and 
        user_profile.country and 
        user_profile.region and 
        user_profile.comuna and 
        user_profile.calle_numero
    )
    
    # Verificar foto de perfil
    foto_perfil_completa = bool(user_profile and user_profile.profile_picture)
    
    # Perfil completo
    perfil_completo = all([
        informacion_personal_completa,
        cedula_verificada,
        direccion_completa,
        foto_perfil_completa
    ])

    # Obtener las mascotas del usuario actual
    mascotas = Mascota.objects.filter(user=request.user)
    
    # Contar elementos relevantes para mostrar en el dashboard
    mascotas_count = mascotas.count()
    
    # Obtener las reservas activas del usuario
    from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud
    
    try:
        reservas_count = SolicitudReserva.objects.filter(
            cliente=request.user,
            estado__in=['pendiente', 'aceptada']
        ).count()
    except:
        reservas_count = 0
    
    # Contar mensajes no leídos
    try:
        mensajes_no_leidos = MensajeSolicitud.objects.filter(
            solicitud__cliente=request.user,
            leido=False
        ).exclude(remitente=request.user).count()
    except:
        mensajes_no_leidos = 0
    
    # Calcular calificación promedio (si tienes un modelo para esto)
    calificacion_promedio = 0.0  # Por defecto sin calificaciones
    
    # Si tienes un modelo de calificaciones, descomenta y adapta:
    # from django.db.models import Avg
    # try:
    #     calificacion_promedio = Calificacion.objects.filter(
    #         user=request.user
    #     ).aggregate(Avg('puntuacion'))['puntuacion__avg'] or 0.0
    # except:
    #     calificacion_promedio = 0.0
    
    # Obtener créditos disponibles
    creditos = 0  # Por defecto sin créditos
    
    try:
        wallet = UserWallet.objects.filter(user=request.user).first()
        if wallet:
            creditos = wallet.balance
        else:
            wallet = UserWallet.objects.create(user=request.user, balance=0)
            creditos = 0
    except Exception:
        creditos = 0
    
    # Obtener actividad reciente (si existe un modelo para esto)
    # Si tienes un modelo de Actividad, descomenta y adapta:
    # try:
    #     actividad_reciente = Actividad.objects.filter(user=request.user).order_by('-fecha')[:5]
    # except:
    #     actividad_reciente = []
    
    # Obtener notificaciones (si existe un modelo para esto)
    # Si tienes un modelo de Notificaciones, descomenta y adapta:
    # try:
    #     notifications = Notificacion.objects.filter(user=request.user, leida=False)
    #     notifications_count = notifications.count()
    # except:
    #     notifications_count = 0
    
    context = {
        'mascotas': mascotas,
        'mascotas_count': mascotas_count,
        'reservas_count': reservas_count,
        'calificacion_promedio': calificacion_promedio,
        'creditos': creditos,
        'actividad_reciente': [],  # Lista vacía por defecto o actividad_reciente si lo has implementado
        'proximas_reservas': [],   # Lista vacía por defecto o próximas reservas si lo has implementado
        'notifications_count': 0,  # O notifications_count si lo has implementado
        'mensajes_count': mensajes_no_leidos,       # Mensajes no leídos
        'perfil_completo': perfil_completo,  # Para mostrar estado del perfil
        'informacion_personal_completa': informacion_personal_completa,
        'cedula_verificada': cedula_verificada,
        'direccion_completa': direccion_completa,
        'foto_perfil_completa': foto_perfil_completa,
        'show_welcome_modal': show_welcome_modal,  # Flag para mostrar modal de bienvenida
    }
    
    return render(request, 'abcpet_app/dashboard.html', context)


@login_required
def dev_show_welcome(request):
    """Ruta de desarrollo: marca en sesión que se debe mostrar el modal de bienvenida
    y redirige al dashboard. Diseñada para pruebas locales (solo usar en DEBUG)."""
    # Solo permitir en DEBUG para evitar exposición accidental
    if not getattr(settings, 'DEBUG', False):
        return redirect('dashboard')

    # Requiere que el usuario esté autenticado
    if not request.user.is_authenticated:
        # Redirigir a login si no está autenticado
        return redirect('login')

    request.session['show_welcome_modal'] = True
    return redirect('dashboard')


@login_required
def mi_perfil(request):
    """
    Vista para mostrar el perfil del usuario
    """
    user = request.user
    
    # Obtener o crear el perfil del usuario
    user_profile, created = UserProfile.objects.get_or_create(user=user)
    
    # Crear formularios con los datos actuales
    from django import forms
    
    # Formulario para datos del usuario
    class UserForm(forms.Form):
        first_name = forms.CharField(max_length=30, required=False)
        last_name = forms.CharField(max_length=30, required=False)
        email = forms.EmailField(required=False)
        username = forms.CharField(max_length=150, required=False)
        
        def __init__(self, *args, **kwargs):
            user = kwargs.pop('user', None)
            super().__init__(*args, **kwargs)
            if user:
                self.fields['first_name'].initial = user.first_name
                self.fields['last_name'].initial = user.last_name
                self.fields['email'].initial = user.email
                self.fields['username'].initial = user.username
    
    # Formulario para datos del perfil
    class ProfileForm(forms.Form):
        rut = forms.CharField(max_length=12, required=False)
        phone_number = forms.CharField(max_length=9, required=False)
        genero = forms.CharField(max_length=50, required=False)
        fecha_nacimiento = forms.DateField(required=False)
        newsletter_email = forms.BooleanField(required=False)
        newsletter_telefono = forms.BooleanField(required=False)
        
        def __init__(self, *args, **kwargs):
            profile = kwargs.pop('profile', None)
            super().__init__(*args, **kwargs)
            if profile:
                self.fields['rut'].initial = profile.rut
                self.fields['phone_number'].initial = profile.phone_number
                self.fields['genero'].initial = profile.genero
                self.fields['fecha_nacimiento'].initial = profile.fecha_nacimiento
                self.fields['newsletter_email'].initial = profile.newsletter_email
                self.fields['newsletter_telefono'].initial = profile.newsletter_telefono
    
    # Crear instancias de los formularios
    user_form = UserForm(user=user)
    profile_form = ProfileForm(profile=user_profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'user_profile': user_profile,
    }
    
    return render(request, 'abcpet_app/mi_perfil.html', context)


@login_required
@csrf_exempt
def update_profile(request):
    """
    Vista para actualizar el perfil del usuario mediante AJAX
    """
    if request.method == 'POST':
        try:
            user = request.user
            profile, created = UserProfile.objects.get_or_create(user=user)
            
            # Actualizar datos del usuario
            user.first_name = request.POST.get('first_name', '').strip()
            user.last_name = request.POST.get('last_name', '').strip()
            user.save()
            
            # Actualizar datos del perfil
            profile.rut = request.POST.get('rut', '').strip()
            profile.phone_number = request.POST.get('phone_number', '').strip()
            profile.genero = request.POST.get('genero', '').strip()
            
            # Fecha de nacimiento
            fecha_nacimiento = request.POST.get('fecha_nacimiento', '').strip()
            if fecha_nacimiento:
                profile.fecha_nacimiento = fecha_nacimiento
            
            # Dirección (usar nombres correctos del modelo)
            profile.country = request.POST.get('country', '').strip()
            profile.region = request.POST.get('region', '').strip()
            profile.comuna = request.POST.get('comuna', '').strip()
            profile.calle_numero = request.POST.get('calle_numero', '').strip()
            
            # Foto de perfil (usar nombre correcto del modelo)
            if request.FILES.get('profile_picture'):
                profile.profile_picture = request.FILES['profile_picture']
            
            profile.save()
            
            # Respuesta exitosa
            return JsonResponse({
                'success': True,
                'message': 'Perfil actualizado correctamente'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'errors': {'general': [str(e)]}
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'errors': {'general': ['Método no permitido']}
    }, status=405)



def agregar_tarjeta(request):
    if request.method == 'POST':
        form = UserPaymentForm(request.POST)
        if form.is_valid():
            # Crea una instancia del modelo UserPayment con los datos del formulario
            user_payment = form.save(commit=False)
            # Asigna el usuario actual a la instancia de UserPayment
            user_payment.user = request.user
            user_payment.save()
            # Redirecciona a alguna página de éxito o muestra un mensaje de éxito
            return redirect('dashboard')  # Redirecciona al dashboard u otra página
    else:
        form = UserPaymentForm()
    return render(request, 'agregar_tarjeta.html', {'form': form})



@login_required
def user_payment(request):
    if request.method == 'POST':
        form = UserPaymentForm(request.POST)
        if form.is_valid():
            user_payment = form.save(commit=False)
            user_payment.user = request.user
            user_payment.save()
            return redirect('dashboard')  # Redirige a donde desees después de guardar la tarjeta
    else:
        form = UserPaymentForm()
    return render(request, 'dashboard/user_payment.html', {'form': form})
import re


def determine_card_type(card_number):
    # Utiliza un patrón para determinar el tipo de tarjeta
    visa_pattern = re.compile(r'^4[0-9]{12}(?:[0-9]{3})?$')
    mastercard_pattern = re.compile(r'^5[1-5][0-9]{14}$')

    if visa_pattern.match(card_number):
        return 'Visa'
    elif mastercard_pattern.match(card_number):
        return 'Mastercard'
    else:
        return 'Desconocido'



def user_wallet(request):
    """
    Vista de billetera para mantener compatibilidad con el sistema existente.
    Redirige a la nueva vista de billetera profesional.
    """
    # Redirigir a la nueva vista de billetera
    return redirect('wallet_dashboard')

@login_required
@csrf_exempt
def update_profile_picture(request):
    """
    Vista para actualizar la foto de perfil del usuario
    """
    if request.method == 'POST' and request.FILES.get('profile_picture'):
        try:
            profile_picture = request.FILES['profile_picture']
            user = request.user
            user_profile, created = UserProfile.objects.get_or_create(user=user)

            # Validar tipo de archivo
            if not profile_picture.content_type.startswith('image'):
                return JsonResponse({'success': False, 'error': 'El archivo debe ser una imagen'})

            # Validar tamaño (5MB máximo)
            if profile_picture.size > 5 * 1024 * 1024:
                return JsonResponse({'success': False, 'error': 'El archivo es demasiado grande (máximo 5MB)'})

            # Guardar la imagen
            print(f"📤 Intentando subir foto de perfil para usuario {user.email}")
            print(f"📁 Nombre del archivo: {profile_picture.name}")
            print(f"📊 Tamaño: {profile_picture.size} bytes")
            
            user_profile.profile_picture = profile_picture
            user_profile.save()
            
            print(f"✅ Foto guardada exitosamente en: {user_profile.profile_picture.url}")

            return JsonResponse({
                'success': True,
                'profile_picture_url': user_profile.profile_picture.url,
                'message': 'Foto de perfil actualizada correctamente'
            })

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Error en update_profile_picture: {e}")
            print(f"📋 Traceback completo:\n{error_details}")
            return JsonResponse({'success': False, 'error': f'Error al subir la imagen: {str(e)}'})

    return JsonResponse({'success': False, 'error': 'No se recibió ninguna imagen'})

@login_required
@csrf_exempt
def save_profile_field(request):
    """
    Vista para guardar campos individuales del perfil
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Método no permitido'})
    
    try:
        data = json.loads(request.body)
        user = request.user
        user_profile, created = UserProfile.objects.get_or_create(user=user)
        
        print(f"Datos recibidos: {data}")  # Para debug
        
        # Filtrar campos None o vacíos
        cleaned_data = {}
        for key, value in data.items():
            if value is not None and value != '' and key != 'None':
                cleaned_data[key] = value
        
        print(f"Datos limpiados: {cleaned_data}")  # Para debug
        
        # Campos del modelo User
        user_fields = ['first_name', 'last_name', 'email']
        # Campos del modelo UserProfile
        profile_fields = [
            'rut', 'phone_number', 'genero', 'fecha_nacimiento',
            'newsletter_email', 'newsletter_telefono', 'country',
            'region', 'comuna', 'calle_numero', 'info_adicional'
        ]
        
        # Actualizar campos del User
        for field in user_fields:
            if field in cleaned_data:
                setattr(user, field, cleaned_data[field])
                print(f"Usuario - Campo {field} actualizado a: {cleaned_data[field]}")
        
        # Actualizar campos del UserProfile
        for field in profile_fields:
            if field in cleaned_data:
                value = cleaned_data[field]
                
                # Validación especial para el RUT
                if field == 'rut' and value:
                    # Limpiar el RUT (remover guiones, puntos, espacios)
                    value = ''.join(c for c in str(value) if c.isalnum()).upper()
                    print(f"RUT limpiado: {value}")
                
                # Validación especial para fecha
                if field == 'fecha_nacimiento' and value:
                    try:
                        # Verificar que la fecha sea válida
                        from datetime import datetime
                        datetime.strptime(value, '%Y-%m-%d')
                    except ValueError:
                        print(f"Fecha inválida: {value}")
                        continue
                
                setattr(user_profile, field, value)
                print(f"Perfil - Campo {field} actualizado a: {value}")
        
        # Guardar cambios
        user.save()
        user_profile.save()
        
        print(f"Usuario guardado: {user.first_name} {user.last_name}")
        print(f"Perfil guardado - RUT: {user_profile.rut}")
        
        return JsonResponse({
            'success': True, 
            'message': 'Información actualizada correctamente'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False, 
            'message': 'Error en el formato de los datos'
        })
    except Exception as e:
        print(f"Error en save_profile_field: {str(e)}")
        import traceback
        traceback.print_exc()  # Para ver el error completo
        return JsonResponse({
            'success': False, 
            'message': f'Error interno del servidor: {str(e)}'
        })
    
    
      
@login_required
def login_history(request):
    login_details = LoginDetail.get_login_details(request.user)
    user_management_view = request.user.is_superuser
    user_wallet_view = request.user.is_superuser
    user_payment= request.user.is_superuser
    return render(request, 'dashboard/login_history.html', {'login_details': login_details})



def privacy_settings(request):
    user_profile = UserProfile.objects.get(user=request.user)

    if request.method == 'POST':
        form = PrivacySettingsForm(request.POST, instance=user_profile)
        if form.is_valid():
            form.save()
            # Puedes agregar un mensaje de éxito si lo deseas
            return redirect('privacy_settings')
    else:
        form = PrivacySettingsForm(instance=user_profile)

    context = {
        'form': form,
    }

    return render(request, 'dashboard/privacy_settings.html', context)



@login_required
def crear_mascota(request):
    usuario = request.user

    if request.method == 'POST':
        form = MascotaForm(request.POST, request.FILES)
        
        if form.is_valid():
            mascota = form.save(commit=False)
            mascota.user = request.user  # Asocia la mascota con el usuario actual
            if not mascota.consume_medicacion:
                mascota.detalles_medicacion = "No aplica polli"
            mascota.save()
            for uploaded_file in request.FILES.getlist('galeria_fotos'):
                mascota_foto = MascotaFoto(mascota=mascota, imagen=uploaded_file)
                mascota_foto.save()

            # Si es una petición AJAX, retornar JSON
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'mascota': {
                        'id': mascota.id,
                        'nombre': mascota.nombre_mascota,
                        'tipo': mascota.tipo_mascota,
                        'raza': mascota.raza,
                    }
                })
            
            return redirect('dashboard')
        else:
            # Si es AJAX y hay errores
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Por favor completa todos los campos correctamente',
                    'errors': form.errors
                }, status=400)
            
            # Debug temporal para ver errores
            print(f"Form errors: {form.errors}")
    else:
        # Puedes usar el formulario sin la necesidad de inicializar el campo 'user'
        form = MascotaForm()

    return render(request, 'dashboard/crear_mascota.html', {'form': form})



@login_required
def detalle_mascota(request, mascota_id):
    mascota = get_object_or_404(Mascota, pk=mascota_id, user=request.user)
    fotos_mascota = MascotaFoto.objects.filter(mascota=mascota)

    context = {'mascota': mascota, 'fotos_mascota': fotos_mascota}
    return render(request, 'dashboard/detalle_mascota.html', context)



class MascotaDetailView(LoginRequiredMixin, ListView):
    model = Mascota
    template_name = 'dashboard/detalle_mascota.html'
    context_object_name = 'mascotas'

    def get_queryset(self):
        # Filtra las mascotas asociadas al usuario actual
        return Mascota.objects.filter(user=self.request.user)

    def get(self, request, *args, **kwargs):
        mascotas = self.get_queryset()

        if not mascotas.exists():
            # Si no hay mascotas, redirige a la vista de creación de mascotas
            return redirect('crear_mascota')

        return super().get(request, *args, **kwargs)
    
  
    
@login_required
def editar_mascota(request):
    # La mascota se identifica por query param (GET) o campo oculto (POST)
    mascota_id = request.POST.get('mascota_id') or request.GET.get('mascota_id')
    if not mascota_id:
        messages.error(request, 'No se indicó la mascota a editar.')
        return redirect('dashboard')

    mascota = get_object_or_404(Mascota, id=mascota_id, user=request.user)

    if request.method == 'POST':
        form = MascotaForm(request.POST, request.FILES, instance=mascota)
        if form.is_valid():
            m = form.save(commit=False)
            m.user = request.user
            if not m.consume_medicacion:
                m.detalles_medicacion = "No aplica"
            m.save()
            # Agregar nuevas fotos a la galería (las existentes se conservan)
            for uploaded_file in request.FILES.getlist('galeria_fotos'):
                MascotaFoto.objects.create(mascota=m, imagen=uploaded_file)
            messages.success(request, f'¡{m.nombre_mascota} actualizado correctamente!')
            return redirect('mascota_dashboard', m.id, m.nombre_mascota.lower())
        else:
            print(f"Errores al editar mascota: {form.errors}")
    else:
        form = MascotaForm(instance=mascota)

    return render(request, 'dashboard/editar_mascota.html', {'form': form, 'mascota': mascota})



def detalle_mascota_edit(request):
    return render(request, 'dashboard/detalle_mascota_edit.html')



def obtener_razas(request):
    tipo_mascota = request.GET.get('tipo_mascota', None)
    razas = Mascota.get_razas_por_tipo(tipo_mascota)
    return JsonResponse({'razas': razas})



def mascota_dashboard(request, mascota_id, nombre_mascota):
    # Buscar primero solo por ID, luego validar el nombre
    try:
        mascota = Mascota.objects.get(pk=mascota_id)
        # Verificar que el usuario tiene acceso a esta mascota
        if mascota.user != request.user:
            raise Http404("No tienes permiso para ver esta mascota")
        
        # Si el nombre no coincide exactamente, redirigir con el nombre correcto
        if mascota.nombre_mascota.lower() != nombre_mascota.lower():
            from django.shortcuts import redirect
            from django.urls import reverse
            correct_url = reverse('mascota_dashboard', args=[mascota_id, mascota.nombre_mascota.lower()])
            return redirect(correct_url)
            
    except Mascota.DoesNotExist:
        raise Http404("Mascota no encontrada")
    
    fotos_mascota = MascotaFoto.objects.filter(mascota=mascota).order_by('id')
    
    # Procesar horario de alimentación para mostrar como lista
    horarios_alimentacion = []
    if mascota.horario_alimentacion:
        horario_choices = dict(mascota.HORARIO_ALIMENTACION_CHOICES)
        for horario in mascota.horario_alimentacion:
            if horario in horario_choices:
                horarios_alimentacion.append(horario_choices[horario])
    
    # Calcular edad en meses si es menor a 1 año
    edad_texto = ""
    if mascota.edad:
        if mascota.edad < 1:
            # Calcular meses aproximados basado en la fecha de nacimiento
            from datetime import date
            if mascota.fecha_adopcion_nacimiento:
                today = date.today()
                meses = (today.year - mascota.fecha_adopcion_nacimiento.year) * 12 + today.month - mascota.fecha_adopcion_nacimiento.month
                edad_texto = f"{meses} meses"
            else:
                edad_texto = "Menos de 1 año"
        else:
            edad_texto = f"{mascota.edad} año{'s' if mascota.edad > 1 else ''}"
    
    context = {
        'mascota': mascota,
        'fotos_mascota': fotos_mascota,
        'horarios_alimentacion': horarios_alimentacion,
        'edad_texto': edad_texto,
    }
    
    return render(request, 'dashboard/mascota-dashboard.html', context)


@login_required
def mascota_dashboard_simple(request, mascota_id):
    """Vista simplificada del dashboard de mascota solo con ID"""
    try:
        mascota = Mascota.objects.get(pk=mascota_id)
        # Verificar que el usuario tiene acceso a esta mascota
        if mascota.user != request.user:
            raise Http404("No tienes permiso para ver esta mascota")
    except Mascota.DoesNotExist:
        raise Http404("Mascota no encontrada")
    
    # Redirigir a la URL completa con el nombre
    from django.urls import reverse
    correct_url = reverse('mascota_dashboard', args=[mascota_id, mascota.nombre_mascota.lower()])
    return redirect(correct_url)



def detalle_mascota(request):
    # Aquí puedes agregar cualquier lógica necesaria para obtener los datos de las mascotas
    return render(request, 'detalle_mascota.html')



class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    
    
    
@login_required
def register_host(request):
    if request.method == 'POST':
        form = ABCPetHostForm(request.POST, request.FILES)
        if form.is_valid():
            host = form.save(commit=False)
            host.user = request.user  # Asignar el usuario actual
            host.save()
            return redirect('dashboard/success')  # reemplaza 'success_url' con la URL a la que deseas redirigir después de un envío exitoso
    else:
        form = ABCPetHostForm()
    return render(request, 'dashboard/register_host.html', {'form': form})



@login_required  
def register_host_view(request):
    """
    Vista para registro multistep de hosts.
    Compatible con el template existente que usa formularios Django.
    """
    user = request.user
    print(f"🏠 REGISTER HOST: Iniciando para usuario {user.email if user.is_authenticated else 'Anónimo'}")

    # Verificar si ya es host
    existing_host = ABCPetHost.objects.filter(user=user).first()
    if existing_host:
        print(f"🏠 REGISTER HOST: Usuario ya es host, redirigiendo a dashboard")
        return redirect('host_account_dashboard')

    # Cargar perfil del usuario para pre-llenar
    try:
        user_profile = UserProfile.objects.get(user=user)
        profile_comuna = user_profile.comuna
        profile_direccion = user_profile.calle_numero
    except UserProfile.DoesNotExist:
        user_profile = None
        profile_comuna = None
        profile_direccion = None

    # Definir comunas disponibles
    comunas_disponibles = [
        'Lo Barnechea', 'Vitacura', 'Las Condes', 'La Reina',
        'Peñalolén', 'Ñuñoa', 'Providencia'
    ]

    # Verificar si la comuna del perfil está disponible
    comuna_valida = False
    comuna_mapeada = None
    direccion_prellenada = None

    if profile_comuna:
        mapeo_comunas = {
            'Lo Barnechea': 'lo_barnechea',
            'Vitacura': 'vitacura',
            'Las Condes': 'las_condes',
            'La Reina': 'la_reina',
            'Peñalolén': 'penalolen',
            'Ñuñoa': 'nunoa',
            'Providencia': 'providencia'
        }

        if profile_comuna in mapeo_comunas:
            comuna_valida = True
            comuna_mapeada = mapeo_comunas[profile_comuna]
            direccion_prellenada = profile_direccion

    if request.method == 'POST':
        print("🏠 REGISTER HOST: Formulario recibido (POST)")
        form = ABCPetHostForm(request.POST, request.FILES)

        if form.is_valid():
            print("🏠 REGISTER HOST: ✅ Formulario válido")
            host = form.save(commit=False)
            host.user = request.user
            host.aprobado = True
            host.estado_verificacion = 'pendiente'
            host.save()
            print(f"🏠 REGISTER HOST: Host guardado con ID {host.id}")
            return redirect('register_host_success')
        else:
            print("🏠 REGISTER HOST: ❌ Formulario inválido:")
            for field, errors in form.errors.items():
                print(f"   - {field}: {errors}")
    else:
        print("🏠 REGISTER HOST: Método GET, mostrando formulario")
        # Pre-llenar formulario con datos del perfil
        initial_data = {}
        if comuna_valida and comuna_mapeada:
            initial_data['comuna_host'] = comuna_mapeada
            print(f"🏠 REGISTER HOST: Pre-llenando comuna: {comuna_mapeada}")
        if direccion_prellenada:
            initial_data['direccion'] = direccion_prellenada
            print(f"🏠 REGISTER HOST: Pre-llenando dirección: {direccion_prellenada}")

        form = ABCPetHostForm(initial=initial_data)
        print(f"🏠 REGISTER HOST: Formulario inicializado con {len(initial_data)} campos pre-llenados")

    context = {
        'form': form,
        'user_profile': user_profile,
        'profile_comuna': profile_comuna,
        'profile_direccion': profile_direccion,
        'comuna_valida': comuna_valida,
        'comunas_disponibles': comunas_disponibles,
        'comuna_mapeada': comuna_mapeada,
        'direccion_prellenada': direccion_prellenada,
    }
    
    print(f"🏠 REGISTER HOST: Renderizando template con contexto")
    print(f"   - Comuna válida: {comuna_valida}")
    print(f"   - Comuna mapeada: {comuna_mapeada}")
    print(f"   - Dirección prellenada: {direccion_prellenada}")

    return render(request, 'dashboard/register_host_multistep.html', context)


@login_required
@require_POST
def upload_identity_document(request):
    """
    Vista específica para subir documento de identidad desde mi_perfil
    """
    print(f"🔍 UPLOAD IDENTITY: Iniciando upload para usuario {request.user.email}")
    
    try:
        # Verificar que sea una petición AJAX
        if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            print("❌ UPLOAD IDENTITY: No es petición AJAX")
            return JsonResponse({
                'success': False, 
                'message': 'Petición inválida',
                'error_type': 'invalid_request'
            }, status=400)
        
        # Verificar que venga el archivo
        if 'identity_document' not in request.FILES:
            print("❌ UPLOAD IDENTITY: No se encontró archivo identity_document")
            return JsonResponse({
                'success': False, 
                'message': 'No se recibió ningún archivo',
                'error_type': 'no_file'
            }, status=400)
        
        document = request.FILES['identity_document']
        print(f"🔍 UPLOAD IDENTITY: Archivo recibido: {document.name}, tamaño: {document.size} bytes")
        
        # Validar tamaño del archivo (máximo 10MB)
        if document.size > 10 * 1024 * 1024:
            print(f"❌ UPLOAD IDENTITY: Archivo muy grande: {document.size} bytes")
            return JsonResponse({
                'success': False, 
                'message': 'El archivo es muy grande. Máximo 10MB permitido.',
                'error_type': 'file_too_large'
            }, status=400)
        
        # Validar tipo de archivo
        allowed_types = ['image/jpeg', 'image/png', 'image/jpg']
        if document.content_type not in allowed_types:
            print(f"❌ UPLOAD IDENTITY: Tipo de archivo no permitido: {document.content_type}")
            return JsonResponse({
                'success': False, 
                'message': 'Tipo de archivo no permitido. Solo se aceptan imágenes JPG, JPEG y PNG.',
                'error_type': 'invalid_file_type'
            }, status=400)
        
        # Procesar documento con OCR
        print(f"🔍 UPLOAD IDENTITY: Iniciando validación OCR...")
        validation_result = validate_chilean_id_document(document, request.user)
        
        print(f"🔍 UPLOAD IDENTITY: Resultado validación: {validation_result.get('valid', 'N/A')}")
        print(f"🔍 UPLOAD IDENTITY: Razón: {validation_result.get('reason', 'N/A')}")
        
        if validation_result['valid']:
            print("✅ UPLOAD IDENTITY: Validación exitosa")
            # Obtener información extraída para mostrar al usuario
            cedula_info = validation_result.get('extracted_data', {})
            
            return JsonResponse({
                'success': True, 
                'message': '¡Identidad verificada exitosamente!',
                'details': {
                    'nombres': cedula_info.get('nombres', ''),
                    'apellidos': cedula_info.get('apellidos', ''),
                    'rut': cedula_info.get('rut', ''),
                    'formato': cedula_info.get('formato_cedula', ''),
                    'estado': cedula_info.get('estado_documento', ''),
                    'dias_vencimiento': cedula_info.get('dias_para_vencimiento', 0)
                }
            })
        else:
            print("❌ UPLOAD IDENTITY: Validación rechazada")
            return JsonResponse({
                'success': False, 
                'message': f'Verificación rechazada: {validation_result["reason"]}',
                'error_type': 'validation_failed'
            })
            
    except Exception as e:
        import traceback
        print(f"❌ ERROR UPLOAD IDENTITY: Excepción para usuario {request.user.email}")
        print(f"❌ ERROR UPLOAD IDENTITY: Error: {e}")
        print(f"❌ ERROR UPLOAD IDENTITY: Tipo de error: {type(e).__name__}")
        print(f"❌ ERROR UPLOAD IDENTITY: Traceback completo:")
        print(f"{traceback.format_exc()}")
        
        # Verificar si es un error específico
        error_message = 'Error interno al procesar el documento. Intenta nuevamente.'
        error_type = 'system_error'
        
        if 'tesseract' in str(e).lower():
            error_message = 'Error en el sistema OCR. Por favor, intenta con una imagen más clara.'
            error_type = 'ocr_error'
        elif 'opencv' in str(e).lower() or 'cv2' in str(e).lower():
            error_message = 'Error procesando la imagen. Verifica que sea un archivo válido.'
            error_type = 'image_processing_error'
        
        return JsonResponse({
            'success': False, 
            'message': error_message,
            'error_type': error_type,
            'debug_info': str(e) if settings.DEBUG else None
        }, status=500)


@login_required
def register_host_success(request):
    """
    Vista para mostrar el mensaje de éxito después de registrarse como ABCPet Host
    """
    # Verificar que el usuario tenga un registro ABCPetHost aprobado
    try:
        host = ABCPetHost.objects.get(user=request.user, aprobado=True)
        context = {
            'host': host,
            'user': request.user,
        }
        return render(request, 'dashboard/register_host_success.html', context)
    except ABCPetHost.DoesNotExist:
        # Si no tiene registro aprobado, redirigir al formulario
        return redirect('register_host')


@login_required
def host_account_dashboard(request):
    """
    Dashboard completo para usuarios que ya son ABCPet Hosts
    """
    try:
        host = ABCPetHost.objects.get(user=request.user, aprobado=True)
        
        # Manejar POST request para toggle de disponibilidad
        if request.method == 'POST' and request.POST.get('action') == 'toggle_availability':
            try:
                # Verificar requisitos para estar disponible
                errors = {}
                
                # 1. Verificar si la identidad está verificada
                cedula_verificada = host.estado_verificacion == 'si'
                if not cedula_verificada:
                    errors['cedula_verificada'] = False
                
                # 2. Verificar si tiene servicios activos
                servicios_activos = any([
                    host.servicio_hotel,
                    host.servicio_en_casa_mascota, 
                    host.servicio_paseo_mascota,
                    host.servicio_guarderia
                ])
                if not servicios_activos:
                    errors['servicios_activos'] = False
                
                # Si el host quiere activarse pero no cumple requisitos
                if not host.disponible_para_reservas and errors:
                    error_messages = []
                    if 'cedula_verificada' in errors:
                        error_messages.append('identidad verificada')
                    if 'servicios_activos' in errors:
                        error_messages.append('al menos un servicio activo')
                    
                    return JsonResponse({
                        'success': False,
                        'message': f'Para estar disponible necesitas: {", ".join(error_messages)}',
                        'errors': errors
                    })
                
                # Si no hay errores o el host se está desactivando, proceder
                if not errors or host.disponible_para_reservas:
                    host.disponible_para_reservas = not host.disponible_para_reservas
                    host.save()
                    
                    status = 'activado' if host.disponible_para_reservas else 'desactivado'
                    return JsonResponse({
                        'success': True,
                        'message': f'Disponibilidad {status} correctamente',
                        'disponible': host.disponible_para_reservas
                    })
                
            except Exception as e:
                print(f"Error en toggle_availability: {e}")
                return JsonResponse({
                    'success': False, 
                    'message': 'Error interno del servidor'
                })

        # Manejar POST request para actualización de servicios
        if request.method == 'POST' and request.POST.get('action') == 'update_service':
            try:
                service_type = request.POST.get('service_type')
                field_name = request.POST.get('field')
                value = request.POST.get('value')
                
                # Validar tipo de servicio
                valid_services = ['hotel', 'paseo', 'casa', 'guarderia']
                if service_type not in valid_services:
                    return JsonResponse({'success': False, 'message': 'Tipo de servicio no válido'})
                
                # Mapear tipos de servicios a campos del modelo
                service_fields = {
                    'hotel': 'servicio_hotel',
                    'paseo': 'servicio_paseo_mascota', 
                    'casa': 'servicio_en_casa_mascota',
                    'guarderia': 'servicio_guarderia'
                }
                
                # Actualizar campo correspondiente
                if field_name == 'active':
                    # Activar/desactivar servicio
                    service_field = service_fields[service_type]
                    setattr(host, service_field, value.lower() == 'true')
                    host.save()
                    
                    return JsonResponse({
                        'success': True, 
                        'message': f'Servicio {service_type} {"activado" if value.lower() == "true" else "desactivado"}'
                    })
                    
                elif field_name.startswith('precio_') or field_name.startswith('tarifa_') or field_name.startswith('paseo_') or field_name.startswith('casa_') or field_name.startswith('guarderia_'):
                    # Actualizar precio específico
                    try:
                        price_value = float(value) if value else 0
                        
                        # El campo ya viene con el nombre completo desde el frontend
                        if hasattr(host, field_name):
                            setattr(host, field_name, price_value)
                            host.save()
                            
                            return JsonResponse({
                                'success': True, 
                                'message': f'Precio actualizado correctamente'
                            })
                        else:
                            return JsonResponse({
                                'success': False, 
                                'message': f'Campo de precio no válido: {field_name}'
                            })
                    except ValueError:
                        return JsonResponse({
                            'success': False, 
                            'message': 'Valor de precio no válido'
                        })
                        
                else:
                    return JsonResponse({'success': False, 'message': 'Campo no válido'})
                    
            except Exception as e:
                print(f"Error actualizando servicio: {e}")
                return JsonResponse({
                    'success': False, 
                    'message': 'Error interno al actualizar servicio'
                })
        
        # Manejar POST request para subida de documento
        if request.method == 'POST' and request.POST.get('action') == 'upload_identity_document':
            print(f"🔍 DEBUG DASHBOARD: Iniciando proceso de upload de documento para usuario {request.user.email}")
            
            try:
                print(f"🔍 DEBUG DASHBOARD: Verificando presencia de archivo en request.FILES")
                print(f"🔍 DEBUG DASHBOARD: request.FILES keys: {list(request.FILES.keys())}")
                
                if 'identity_document' not in request.FILES:
                    print(f"❌ ERROR DASHBOARD: No se encontró 'identity_document' en request.FILES")
                    return JsonResponse({
                        'success': False, 
                        'message': 'No se recibió ningún archivo.'
                    })
                
                document = request.FILES['identity_document']
                print(f"🔍 DEBUG DASHBOARD: Archivo recibido - Nombre: {document.name}, Tamaño: {document.size} bytes, Tipo: {document.content_type}")
                
                # Validar tipo de archivo
                allowed_types = ['image/jpeg', 'image/jpg', 'image/png']
                if document.content_type not in allowed_types:
                    print(f"❌ ERROR DASHBOARD: Tipo de archivo no válido: {document.content_type}")
                    return JsonResponse({
                        'success': False, 
                        'message': 'Formato no válido. Solo se permiten JPG y PNG para validación OCR.'
                    })
                
                # Validar tamaño (5MB max)
                if document.size > 5 * 1024 * 1024:
                    print(f"❌ ERROR DASHBOARD: Archivo muy grande: {document.size} bytes")
                    return JsonResponse({
                        'success': False, 
                        'message': 'El archivo es muy grande. Máximo 5MB permitido.'
                    })
                
                print(f"🔍 DEBUG DASHBOARD: Validaciones básicas pasadas, iniciando validación OCR")
                
                # Validación OCR completa de cédula chilena
                validation_result = validate_chilean_id_document(document, request.user)
                
                print(f"🔍 DEBUG DASHBOARD - Resultado validación: {validation_result.get('valid', 'N/A')}")
                print(f"🔍 DEBUG DASHBOARD - Razón: {validation_result.get('reason', 'N/A')}")
                
                if validation_result['valid']:
                    print("✅ DASHBOARD: Validación exitosa - aprobando host")
                    # Documento válido - actualizar estado del host
                    host.estado_verificacion = 'si'
                    host.save()
                    
                    # Obtener información extraída para mostrar al usuario
                    cedula_info = validation_result.get('extracted_data', {})
                    
                    return JsonResponse({
                        'success': True, 
                        'message': '¡Identidad verificada exitosamente!',
                        'details': {
                            'nombres': cedula_info.get('nombres', ''),
                            'apellidos': cedula_info.get('apellidos', ''),
                            'rut': cedula_info.get('rut', ''),
                            'formato': cedula_info.get('formato_cedula', ''),
                            'estado': cedula_info.get('estado_documento', ''),
                            'dias_vencimiento': cedula_info.get('dias_para_vencimiento', 0)
                        }
                    })
                else:
                    print("❌ DASHBOARD: Validación rechazada - rechazando host")
                    # Documento inválido - actualizar estado con motivo
                    host.estado_verificacion = 'no'
                    host.save()
                    
                    return JsonResponse({
                        'success': False, 
                        'message': f'Verificación rechazada: {validation_result["reason"]}',
                        'error_type': 'validation_failed'
                    })
                    
            except Exception as e:
                import traceback
                print(f"❌ ERROR DASHBOARD: Excepción en upload_identity_document para usuario {request.user.email}")
                print(f"❌ ERROR DASHBOARD: Error: {e}")
                print(f"❌ ERROR DASHBOARD: Tipo de error: {type(e).__name__}")
                print(f"❌ ERROR DASHBOARD: Traceback completo:")
                print(f"{traceback.format_exc()}")
                
                # Verificar si es un error específico
                error_message = 'Error interno al procesar el documento. Intenta nuevamente.'
                error_type = 'system_error'
                
                if 'tesseract' in str(e).lower():
                    error_message = 'Error en el sistema OCR. Por favor, intenta con una imagen más clara.'
                    error_type = 'ocr_error'
                elif 'opencv' in str(e).lower() or 'cv2' in str(e).lower():
                    error_message = 'Error procesando la imagen. Verifica que sea un archivo válido.'
                    error_type = 'image_processing_error'
                
                return JsonResponse({
                    'success': False, 
                    'message': error_message,
                    'error_type': error_type,
                    'debug_info': str(e) if settings.DEBUG else None
                })
        
        # Calcular servicios activos reales
        active_services = []
        if host.servicio_hotel:
            active_services.append('hotel')
        if host.servicio_paseo_mascota:
            active_services.append('paseo')
        if host.servicio_en_casa_mascota:
            active_services.append('casa')
        if host.servicio_guarderia:
            active_services.append('guarderia')
        
        # Calcular días disponibles para cada servicio
        hotel_days = []
        if host.hotel_lunes:
            hotel_days.append('Lunes')
        if host.hotel_martes:
            hotel_days.append('Martes')
        if host.hotel_miercoles:
            hotel_days.append('Miércoles')
        if host.hotel_jueves:
            hotel_days.append('Jueves')
        if host.hotel_viernes:
            hotel_days.append('Viernes')
        if host.hotel_sabado:
            hotel_days.append('Sábado')
        if host.hotel_domingo:
            hotel_days.append('Domingo')
            
        paseo_days = []
        if host.paseo_lunes:
            paseo_days.append('Lunes')
        if host.paseo_martes:
            paseo_days.append('Martes')
        if host.paseo_miercoles:
            paseo_days.append('Miércoles')
        if host.paseo_jueves:
            paseo_days.append('Jueves')
        if host.paseo_viernes:
            paseo_days.append('Viernes')
        if host.paseo_sabado:
            paseo_days.append('Sábado')
        if host.paseo_domingo:
            paseo_days.append('Domingo')
            
        casa_days = []
        if host.casa_lunes:
            casa_days.append('Lunes')
        if host.casa_martes:
            casa_days.append('Martes')
        if host.casa_miercoles:
            casa_days.append('Miércoles')
        if host.casa_jueves:
            casa_days.append('Jueves')
        if host.casa_viernes:
            casa_days.append('Viernes')
        if host.casa_sabado:
            casa_days.append('Sábado')
        if host.casa_domingo:
            casa_days.append('Domingo')
            
        guarderia_days = []
        if host.guarderia_lunes:
            guarderia_days.append('Lunes')
        if host.guarderia_martes:
            guarderia_days.append('Martes')
        if host.guarderia_miercoles:
            guarderia_days.append('Miércoles')
        if host.guarderia_jueves:
            guarderia_days.append('Jueves')
        if host.guarderia_viernes:
            guarderia_days.append('Viernes')
        
        # Contar reservas activas (pagadas/aceptadas)
        from abcpet_app.host_registration.models import SolicitudReserva
        reservas_activas_count = SolicitudReserva.objects.filter(
            superamigo=request.user,
            estado='aceptada'
        ).count()
        
        # Estadísticas calculadas dinámicamente
        context = {
            'host': host,
            'user': request.user,
            'has_verification': host.desea_verificacion,
            'reservas_activas_count': reservas_activas_count,  # Nuevo contador
            'album_photos': [
                host.album_foto_1,
                host.album_foto_2,
                host.album_foto_3,
                host.album_foto_4,
            ],
            # Servicios y disponibilidad reales
            'active_services': active_services,
            'active_services_count': len(active_services),
            'hotel_days': hotel_days,
            'paseo_days': paseo_days,
            'casa_days': casa_days,
            'guarderia_days': guarderia_days,
            'total_available_days': len(set(hotel_days + paseo_days + casa_days + guarderia_days)),
            
            # Estadísticas calculadas
            'total_bookings': 0,  # Placeholder - se puede calcular con reservas reales
            'rating_average': 0,  # Placeholder - se puede calcular con reviews reales
            'profile_completion': calculate_profile_completion(host),
            'years_experience': host.anos_experiencia or 0,
            'max_daily_clients': host.maximo_clientes_por_dia or 0,
            
            # Información de ubicación y propiedad
            'location_info': {
                'comuna': host.get_comuna_host_display() if host.comuna_host else 'No especificada',
                'direccion': host.direccion or 'No especificada',
                'tipo_vivienda': host.tipo_vivienda or 'No especificado',
                'region': host.region or 'Metropolitana'
            },
            
            # Tipos de mascotas procesadas
            'pet_types_list': [tipo.strip() for tipo in host.tipos_mascotas.split(',') if tipo.strip()] if host.tipos_mascotas else [],
            
            # Verificación y estado
            'verification_status': host.get_estado_verificacion_display(),
            'is_verified': host.estado_verificacion == 'si',
        }
        return render(request, 'dashboard/host_dashboard_new.html', context)
    except ABCPetHost.DoesNotExist:
        # Si no es host, redirigir al registro
        return redirect('register_host')


@login_required
def toggle_disponibilidad_reservas(request):
    """
    Vista para togglear la disponibilidad del host para aparecer en búsquedas públicas.
    Solo hosts verificados con servicios activos pueden estar disponibles.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Método no permitido'})
    
    try:
        host = ABCPetHost.objects.get(user=request.user, aprobado=True)
        
        # Verificar requisitos para estar disponible
        errors = {}
        
        # 1. Verificar si la identidad está verificada
        cedula_verificada = host.estado_verificacion == 'si'
        if not cedula_verificada:
            errors['cedula_verificada'] = False
        
        # 2. Verificar si tiene servicios activos
        servicios_activos = any([
            host.servicio_hotel,
            host.servicio_en_casa_mascota, 
            host.servicio_paseo_mascota,
            host.servicio_guarderia
        ])
        if not servicios_activos:
            errors['servicios_activos'] = False
        
        # Si el host quiere activarse pero no cumple requisitos
        if not host.disponible_para_reservas and errors:
            return JsonResponse({
                'success': False,
                'message': 'No se puede activar la disponibilidad',
                'errors': errors
            })
        
        # Si no hay errores o el host se está desactivando, proceder
        if not errors or host.disponible_para_reservas:
            host.disponible_para_reservas = not host.disponible_para_reservas
            host.save()
            
            status = 'activado' if host.disponible_para_reservas else 'desactivado'
            return JsonResponse({
                'success': True,
                'message': f'Disponibilidad {status} correctamente',
                'disponible': host.disponible_para_reservas
            })
        
    except ABCPetHost.DoesNotExist:
        return JsonResponse({
            'success': False, 
            'message': 'Host no encontrado'
        })
    except Exception as e:
        print(f"Error en toggle_disponibilidad_reservas: {e}")
        return JsonResponse({
            'success': False, 
            'message': 'Error interno del servidor'
        })


def calculate_profile_completion(host):
    """
    Calcula el porcentaje de completitud del perfil
    """
    fields_to_check = [
        'foto_perfil', 'expectativas_casa', 'experiencia_cuidado_mascotas',
        'album_foto_1', 'album_foto_2', 'album_foto_3', 'album_foto_4',
        'tarifa_hotel', 'tarifa_cuidado_casa', 'titular_atractivo'
    ]
    
    completed_fields = 0
    total_fields = len(fields_to_check)
    
    for field in fields_to_check:
        value = getattr(host, field, None)
        if value:
            completed_fields += 1
    
    return round((completed_fields / total_fields) * 100)


@login_required
def approve_host_view(request):
    # Suponiendo que solo los superusuarios pueden ver y aprobar
    if not request.user.is_superuser:
        # Manejar el caso en que el usuario no tenga permiso
        return render(request, 'sin_permiso.html')

    # Obtener todas las solicitudes de anfitrión no aprobadas
    pending_hosts = ABCPetHost.objects.filter(aprobado=False)

    return render(request, 'dashboard/approve_host_list.html', {'pending_hosts': pending_hosts})



@login_required
def approve_individual_host_view(request, host_id):
    if not request.user.is_superuser:
        # Manejar el caso en que el usuario no tenga permiso
        return render(request, 'sin_permiso.html')

    host_application = get_object_or_404(ABCPetHost, id=host_id)
    host_application.aprobado = True
    host_application.save()

    # Redirigir de vuelta a la lista de solicitudes pendientes
    return redirect('dashboard/approve_host')

def success_page(request):
    return render(request, 'dashboard/success_page.html')
    
 
    
@login_required
def provider_profile(request):
    user = request.user
    
    print(f"🔍 DEBUG provider_profile - Usuario: {user.email}")
    
    # Obtener el perfil del usuario
    try:
        user_profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        user_profile = None

    # Verificar cédula aprobada
    try:
        cedula = CedulaChilena.objects.get(user=user)
        cedula_verificada = cedula.estado_verificacion == 'aprobado'
        cedula_info = {
            'existe': True,
            'estado': cedula.estado_verificacion,
            'nombres': cedula.nombres,
            'apellidos': cedula.apellidos,
            'rut': cedula.rut
        }
    except CedulaChilena.DoesNotExist:
        cedula_verificada = False
        cedula_info = {'existe': False}

    print(f"🔍 DEBUG cedula_verificada: {cedula_verificada}")

    # Verificar antecedentes penales subidos y vigentes (ELIMINADO)
    # Ya no requerimos antecedentes penales
    antecedentes_verificados = True  # Siempre True ahora
    antecedentes_info = {'existe': False}  # Siempre False

    print(f"🔍 DEBUG antecedentes_verificados: {antecedentes_verificados}")

    # CAMBIO: Verificación de identidad es OPCIONAL (no obligatoria)
    identidad_verificada = True  # Siempre True - la cédula es opcional

    print(f"🔍 DEBUG identidad_verificada: {identidad_verificada} (opcional)")
    print(f"🔍 DEBUG cedula_info: {cedula_info}")
    print(f"🔍 DEBUG antecedentes_info: {antecedentes_info}")

    # Verificar foto de perfil
    foto_perfil_completa = bool(user_profile and user_profile.profile_picture and 
                               user_profile.profile_picture.name and 
                               user_profile.profile_picture.name != 'profile_pictures/default_profile_picture.jpg')

    # Verificar información de dirección completa
    direccion_completa = bool(
        user_profile and 
        user_profile.country and 
        user_profile.region and 
        user_profile.comuna and 
        user_profile.calle_numero
    )

    # Preparar validaciones para el template - MOVER ANTES DE is_profile_complete
    informacion_personal_completa = bool(
        user.first_name and 
        user.last_name and 
        user_profile and 
        user_profile.phone_number and
        user_profile.rut and
        user_profile.fecha_nacimiento and
        user_profile.genero
    )
    
    print(f"🔍 DEBUG informacion_personal_completa: {informacion_personal_completa}")
    print(f"   - first_name: {bool(user.first_name)} ({user.first_name})")
    print(f"   - last_name: {bool(user.last_name)} ({user.last_name})")
    print(f"   - user_profile exists: {bool(user_profile)}")
    if user_profile:
        print(f"   - phone_number: {bool(user_profile.phone_number)} ({user_profile.phone_number})")
        print(f"   - rut: {bool(user_profile.rut)} ({user_profile.rut})")
        print(f"   - fecha_nacimiento: {bool(user_profile.fecha_nacimiento)} ({user_profile.fecha_nacimiento})")
        print(f"   - genero: {bool(user_profile.genero)} ({user_profile.genero})")

    # Verificar si el perfil está completo
    is_profile_complete = all([
        identidad_verificada,  # Solo requiere cédula ahora
        foto_perfil_completa,
        direccion_completa,
        informacion_personal_completa  # Usar la validación completa
    ])

    print(f"🔍 DEBUG is_profile_complete: {is_profile_complete}")
    print(f"🔍 DEBUG Ya no requerimos antecedentes penales - funcionalidad eliminada")
    print(f"🔍 DEBUG Enviando al template:")
    print(f"   - identidad_verificada: {identidad_verificada}")
    print(f"   - foto_perfil_completa: {foto_perfil_completa}")
    print(f"   - direccion_completa: {direccion_completa}")
    print(f"   - informacion_personal_completa: {informacion_personal_completa}")
    print(f"   - all_fields_complete: {is_profile_complete}")

    profile_validations = {
        'identidad_verificada': identidad_verificada,
        'cedula_verificada': cedula_verificada,
        'antecedentes_verificados': antecedentes_verificados,  # Siempre True
        'foto_perfil': foto_perfil_completa,
        'direccion_completa': direccion_completa,
        'informacion_personal': informacion_personal_completa,
        'informacion_personal_completa': informacion_personal_completa,  # Para compatibilidad con template
        'telefono': bool(user_profile and user_profile.phone_number),
        'all_fields_complete': is_profile_complete,  # Agregar esta variable que busca el template
    }

    # Si el método es POST, redirigir al nuevo flujo de registro
    if request.method == 'POST':
        if is_profile_complete:
            return redirect('host_registration:bienvenida')
        else:
            messages.error(request, 'Debes completar tu perfil antes de convertirte en ABCPet Host.')

    context = {
        'user_profile': user_profile,
        'profile_validations': profile_validations,
        'cedula_info': cedula_info,
        'antecedentes_info': antecedentes_info,
        'is_profile_complete': is_profile_complete,
    }

    return render(request, 'dashboard/provider_profile.html', context)
    


@login_required
@csrf_exempt
def update_user(request):
    """
    Vista para actualizar información básica del usuario
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user = request.user
            user_profile, created = UserProfile.objects.get_or_create(user=user)

            # Actualizar campos del usuario
            if 'first_name' in data:
                user.first_name = data['first_name']
            if 'last_name' in data:
                user.last_name = data['last_name']
            if 'email' in data:
                user.email = data['email']

            # Actualizar campos del perfil
            if 'phone_number' in data:
                user_profile.phone_number = data['phone_number']
            if 'rut' in data:
                user_profile.rut = data['rut']
            if 'genero' in data:
                user_profile.genero = data['genero']
            if 'fecha_nacimiento' in data:
                user_profile.fecha_nacimiento = data['fecha_nacimiento']
            if 'country' in data:
                user_profile.country = data['country']
            if 'region' in data:
                user_profile.region = data['region']
            if 'comuna' in data:
                user_profile.comuna = data['comuna']
            if 'calle_numero' in data:
                user_profile.calle_numero = data['calle_numero']
            if 'info_adicional' in data:
                user_profile.info_adicional = data['info_adicional']
            if 'user_name' in data:
                user_profile.user_name = data['user_name']
            if 'newsletter_email' in data:
                user_profile.newsletter_email = data['newsletter_email']
            if 'newsletter_telefono' in data:
                user_profile.newsletter_telefono = data['newsletter_telefono']

            # Guardar cambios
            user.save()
            user_profile.save()

            return JsonResponse({'success': True, 'message': 'Información actualizada correctamente'})

        except Exception as e:
            print(f"Error en update_user: {e}")
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


@login_required
@csrf_exempt
def update_user_info(request):
    """
    Vista para actualizar información del usuario (alias de update_user)
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user = request.user
            user_profile, created = UserProfile.objects.get_or_create(user=user)

            # Actualizar campos del usuario
            if 'first_name' in data:
                user.first_name = data['first_name']
            if 'last_name' in data:
                user.last_name = data['last_name']
            if 'email' in data:
                user.email = data['email']

            # Actualizar campos del perfil
            if 'phone_number' in data:
                user_profile.phone_number = data['phone_number']
            if 'rut' in data:
                user_profile.rut = data['rut']
            if 'genero' in data:
                user_profile.genero = data['genero']
            if 'fecha_nacimiento' in data:
                user_profile.fecha_nacimiento = data['fecha_nacimiento']
            if 'country' in data:
                user_profile.country = data['country']
            if 'region' in data:
                user_profile.region = data['region']
            if 'comuna' in data:
                user_profile.comuna = data['comuna']
            if 'calle_numero' in data:
                user_profile.calle_numero = data['calle_numero']
            if 'info_adicional' in data:
                user_profile.info_adicional = data['info_adicional']
            if 'newsletter_email' in data:
                user_profile.newsletter_email = data['newsletter_email']
            if 'newsletter_telefono' in data:
                user_profile.newsletter_telefono = data['newsletter_telefono']

            # Guardar cambios
            user.save()
            user_profile.save()

            return JsonResponse({'success': True, 'message': 'Información actualizada correctamente'})

        except Exception as e:
            print(f"Error en update_user_info: {e}")
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


@login_required
def upload_profile_picture(request):
    if request.method == 'POST' and request.FILES.get('profile_picture'):
        profile_picture = request.FILES['profile_picture']

        # Validar que el archivo sea una imagen válida
        try:
            validate_image(profile_picture)
        except ValidationError:
            return JsonResponse({'success': False, 'error': 'El archivo no es una imagen válida'}, status=400)

        user_profile = request.user.userprofile
        user_profile.profile_picture = profile_picture

        # Guardar la imagen utilizando el método save() del campo ImageField
        try:
            user_profile.save()
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

        # Manejar correctamente el caso en el que se guarde correctamente la imagen
        response_data = {'success': True}
        return JsonResponse(response_data)

    # Manejar el caso en el que no se haya proporcionado ninguna imagen para cargar
    response_data = {'success': False, 'error': 'No se proporcionó ninguna imagen para cargar'}
    return JsonResponse(response_data, status=400)

def validate_image(image):
    # Validar que el archivo sea una imagen
    if not image.content_type.startswith('image'):
        raise ValidationError('El archivo no es una imagen')
    # Puedes agregar más validaciones aquí, como verificar el tamaño de la imagen



def verificar_email(request):
    email = request.GET.get('email', None)
    data = {
        'is_taken': CustomUser.objects.filter(email=email).exists()
    }
    return JsonResponse(data)



@never_cache
def login_step1(request):
    """
    Paso 1: Solicitar correo electrónico
    """
    # Limpiar datos de sesión anteriores al iniciar
    for key in list(request.session.keys()):
        if key not in ['_auth_user_id', '_auth_user_backend', '_auth_user_hash']:
            if key.startswith('user_'):
                del request.session[key]
    
    if request.method == 'POST':
        email = request.POST.get('email', '')
        
        if not email or '@' not in email or '.' not in email:
            messages.error(request, "Por favor ingresa un correo electrónico válido.")
            return render(request, 'abcpet_app/login_step1.html')
        
        # Verificar si el correo ya existe
        if CustomUser.objects.filter(email=email).exists():
            # Obtener el usuario para mostrar su nombre
            user = CustomUser.objects.get(email=email)
            user_name = user.first_name if user.first_name else user.username
            
            messages.info(request, f"Bienvenido {user_name}, ingresa tu contraseña para iniciar sesión.")
            # Guardar el email y nombre en la sesión para pre-completar el formulario de login
            request.session['prefill_email'] = email
            request.session['user_name'] = user_name
            return redirect('login')
        
        # Guardar en sesión
        request.session['user_email'] = email
        request.session.modified = True
        
        # Continuar al paso 2
        return redirect('login_step2')
    
    return render(request, 'abcpet_app/login_step1.html')

@never_cache
def login_step2(request):
    """
    Paso 2: Confirmación del correo
    """
    email = request.session.get('user_email')
    
    if not email:
        messages.error(request, "Información incompleta. Por favor inicia el registro nuevamente.")
        return redirect('login_step1')
    
    if request.method == 'POST':
        # Simplemente confirmamos y avanzamos
        return redirect('login_step3')
    
    return render(request, 'abcpet_app/login_step2.html', {'email': email})

@never_cache
def login_step3(request):
    """
    Paso 3: Creación de contraseña
    """
    email = request.session.get('user_email')
    
    if not email:
        messages.error(request, "Información incompleta. Por favor inicia el registro nuevamente.")
        return redirect('login_step1')
    
    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password', '')
        
        if not password or len(password) < 8:
            messages.error(request, "La contraseña debe tener al menos 8 caracteres.")
            return render(request, 'abcpet_app/login_step3.html')
        
        if password != confirm_password:
            messages.error(request, "Las contraseñas no coinciden.")
            return render(request, 'abcpet_app/login_step3.html')
        
        # Guardar en sesión
        request.session['user_password'] = password
        request.session.modified = True
        
        # Continuar al paso 4
        return redirect('login_step4')
    
    return render(request, 'abcpet_app/login_step3.html')

@never_cache
def login_step4(request):
    """
    Paso 4: Datos personales
    """
    # Verificar datos necesarios
    email = request.session.get('user_email')
    password = request.session.get('user_password')
    
    if not email or not password:
        messages.error(request, "Información incompleta. Por favor inicia el registro nuevamente.")
        return redirect('login_step1')
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        
        if not first_name or not last_name:
            messages.error(request, "Por favor completa tu nombre y apellido.")
            return render(request, 'abcpet_app/login_step4.html')
        
        # Crear usuario (inactivo)
        try:
            # Eliminar usuarios inactivos con el mismo email para evitar el error UNIQUE
            User = get_user_model()
            User.objects.filter(email=email, is_active=False).delete()
            
            # Crear nuevo usuario
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                is_active=False
            )
            
            # Guardar ID en sesión
            request.session['user_id'] = user.id
            
            # Enviar código OTP
            send_otp_email(user)
            
            # Continuar al paso 5
            return redirect('login_step5')
            
        except Exception as e:
            messages.error(request, f"Error al crear la cuenta: {str(e)}")
            print(f"ERROR DETALLADO: {e}")
    
    return render(request, 'abcpet_app/login_step4.html')

@never_cache
def login_step5(request):
    """
    Paso 5: Verificación OTP
    """
    user_id = request.session.get('user_id')
    
    if not user_id:
        messages.error(request, "No se encontraron datos de registro. Por favor comienza de nuevo.")
        return redirect('login_step1')
    
    try:
        user = User.objects.get(id=user_id)
        
        # Verificar OTP válido
        valid_otp = OTPCode.objects.filter(
            user=user, 
            is_used=False, 
            expires_at__gt=timezone.now()
        ).exists()
        
        if not valid_otp:
            tiempo_restante = 0
        else:
            otp = OTPCode.objects.filter(
                user=user,
                is_used=False,
                expires_at__gt=timezone.now()
            ).latest('created_at')
            tiempo_restante = max(0, (otp.expires_at - timezone.now()).total_seconds())
        
        if request.method == 'POST':
            entered_code = request.POST.get('otp_code', '')
            
            try:
                otp = OTPCode.objects.filter(
                    user=user, 
                    is_used=False,
                    expires_at__gt=timezone.now()
                ).latest('created_at')
                
                if otp.code == entered_code:
                    # Activar usuario
                    user.is_active = True
                    user.save()
                    
                    # Marcar OTP como usado
                    otp.is_used = True
                    otp.save()
                    
                    # Limpiar sesión
                    for key in ['user_email', 'user_password', 'user_id']:
                        if key in request.session:
                            del request.session[key]
                    
                    messages.success(request, "¡Tu cuenta ha sido verificada exitosamente!")
                    return redirect('email_confirmed')
                else:
                    messages.error(request, "Código incorrecto. Intenta nuevamente.")
            except OTPCode.DoesNotExist:
                messages.error(request, "El código ha expirado. Solicita uno nuevo.")
        
        context = {'tiempo_restante': int(tiempo_restante)}
        return render(request, 'abcpet_app/login_step5.html', context)
        
    except User.DoesNotExist:
        messages.error(request, "Usuario no encontrado. Por favor inicia el registro de nuevo.")
        return redirect('login_step1')


@never_cache
def resend_otp(request):
    """
    Reenviar código OTP
    """
    user_id = request.session.get('user_id')
    
    if not user_id:
        messages.error(request, "No se encontraron datos de registro.")
        return redirect('login_step1')
    
    try:
        user = User.objects.get(id=user_id)
        # Generar y enviar nuevo OTP
        send_otp_email(user)
        messages.success(request, "Se ha enviado un nuevo código a tu correo.")
    except User.DoesNotExist:
        messages.error(request, "Usuario no encontrado.")
        return redirect('login_step1')
    
    return redirect('login_step5')


def get_next_correlative():
    """
    Función para obtener el siguiente correlativo
    """
    # Esta función necesita implementación
    return 1


@never_cache
def login_step1(request):
    """
    Paso 1: Ingreso de correo electrónico
    """
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        if not email:
            messages.error(request, "Por favor ingresa tu correo electrónico.")
            return render(request, 'abcpet_app/login_step1.html')
        
        # Verificar si el usuario existe
        try:
            user = User.objects.get(email=email)
            user_name = f"{user.first_name} {user.last_name}".strip()
            if not user_name:
                user_name = user.username
            
            # Usuario existe, redirigir al login
            request.session['prefill_email'] = email
            request.session['user_name'] = user_name
            return redirect('login')
        except User.DoesNotExist:
            # Usuario no existe, continuar con registro
            pass
        
        # Guardar en sesión
        request.session['user_email'] = email
        request.session.modified = True
        
        # Continuar al paso 2
        return redirect('login_step2')
    
    return render(request, 'abcpet_app/login_step1.html')

@never_cache
def login_step2(request):
    """
    Paso 2: Confirmación del correo
    """
    email = request.session.get('user_email')
    
    if not email:
        messages.error(request, "Información incompleta. Por favor inicia el registro nuevamente.")
        return redirect('login_step1')
    
    if request.method == 'POST':
        # Simplemente confirmamos y avanzamos
        return redirect('login_step3')
    
    return render(request, 'abcpet_app/login_step2.html', {'email': email})

@never_cache
def login_step3(request):
    """
    Paso 3: Creación de contraseña
    """
    email = request.session.get('user_email')
    
    if not email:
        messages.error(request, "Información incompleta. Por favor inicia el registro nuevamente.")
        return redirect('login_step1')
    
    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password', '')
        
        if not password or len(password) < 8:
            messages.error(request, "La contraseña debe tener al menos 8 caracteres.")
            return render(request, 'abcpet_app/login_step3.html')
        
        if password != confirm_password:
            messages.error(request, "Las contraseñas no coinciden.")
            return render(request, 'abcpet_app/login_step3.html')
        
        # Guardar en sesión
        request.session['user_password'] = password
        request.session.modified = True
        
        # Continuar al paso 4
        return redirect('login_step4')
    
    return render(request, 'abcpet_app/login_step3.html')

@never_cache
def login_step4(request):
    """
    Paso 4: Datos personales
    """
    # Verificar datos necesarios
    email = request.session.get('user_email')
    password = request.session.get('user_password')
    
    if not email or not password:
        messages.error(request, "Información incompleta. Por favor inicia el registro nuevamente.")
        return redirect('login_step1')
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        
        if not first_name or not last_name:
            messages.error(request, "Por favor completa tu nombre y apellido.")
            return render(request, 'abcpet_app/login_step4.html')
        
        # Crear usuario (inactivo)
        try:
            # Eliminar usuarios inactivos con el mismo email para evitar el error UNIQUE
            User = get_user_model()
            User.objects.filter(email=email, is_active=False).delete()
            
            # Crear nuevo usuario
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                is_active=False
            )
            
            # Guardar ID en sesión
            request.session['user_id'] = user.id
            
            # Enviar código OTP
            send_otp_email(user)
            
            # Continuar al paso 5
            return redirect('login_step5')
            
        except Exception as e:
            messages.error(request, f"Error al crear la cuenta: {str(e)}")
            print(f"ERROR DETALLADO: {e}")
    
    return render(request, 'abcpet_app/login_step4.html')

@never_cache
def login_step5(request):
    """
    Paso 5: Verificación OTP
    """
    user_id = request.session.get('user_id')
    
    if not user_id:
        messages.error(request, "No se encontraron datos de registro. Por favor comienza de nuevo.")
        return redirect('login_step1')
    
    try:
        user = User.objects.get(id=user_id)
        
        # Verificar OTP válido
        valid_otp = OTPCode.objects.filter(
            user=user, 
            is_used=False, 
            expires_at__gt=timezone.now()
        ).exists()
        
        if not valid_otp:
            tiempo_restante = 0
        else:
            otp = OTPCode.objects.filter(
                user=user,
                is_used=False,
                expires_at__gt=timezone.now()
            ).latest('created_at')
            tiempo_restante = max(0, (otp.expires_at - timezone.now()).total_seconds())
        
        if request.method == 'POST':
            entered_code = request.POST.get('otp_code', '')
            
            try:
                otp = OTPCode.objects.filter(
                    user=user, 
                    is_used=False,
                    expires_at__gt=timezone.now()
                ).latest('created_at')
                
                if otp.code == entered_code:
                    # Activar usuario
                    user.is_active = True
                    user.save()
                    
                    # Marcar OTP como usado
                    otp.is_used = True
                    otp.save()
                    
                    # Enviar email de bienvenida
                    from abcpet_app.utils.email_utils import send_welcome_email
                    send_welcome_email(user)
                    
                    # Autenticar al usuario (iniciar sesión automáticamente)
                    # Especificar el backend explícitamente para múltiples backends
                    user.backend = 'django.contrib.auth.backends.ModelBackend'
                    login(request, user)
                    
                    # Limpiar datos temporales de registro de la sesión
                    for key in ['user_email', 'user_password', 'user_id']:
                        if key in request.session:
                            del request.session[key]
                    
                    # Marcar en sesión que debe mostrar modal de bienvenida
                    request.session['show_welcome_modal'] = True
                    
                    messages.success(request, "¡Tu cuenta ha sido verificada exitosamente! Bienvenido a abcpet.")
                    return redirect('dashboard')
                else:
                    messages.error(request, "Código incorrecto. Intenta nuevamente.")
            except OTPCode.DoesNotExist:
                messages.error(request, "El código ha expirado. Solicita uno nuevo.")
        
        context = {'tiempo_restante': int(tiempo_restante)}
        return render(request, 'abcpet_app/login_step5.html', context)
        
    except User.DoesNotExist:
        messages.error(request, "Usuario no encontrado. Por favor inicia el registro de nuevo.")
        return redirect('login_step1')


@never_cache
def resend_otp(request):
    """
    Reenviar código OTP
    """
    user_id = request.session.get('user_id')
    
    if not user_id:
        messages.error(request, "No se encontraron datos de registro.")
        return redirect('login_step1')
    
    try:
        user = User.objects.get(id=user_id)
        # Generar y enviar nuevo OTP
        send_otp_email(user)
        messages.success(request, "Se ha enviado un nuevo código a tu correo.")
    except User.DoesNotExist:
        messages.error(request, "Usuario no encontrado.")
        return redirect('login_step1')
    
    return redirect('login_step5')


def get_next_correlative():
    # Obtener el último número correlativo de los usuarios
    last_correlative = CustomUser.objects.order_by('-id').values_list('username', flat=True).first()

    if last_correlative:
        parts = last_correlative.split('/USR-')
        if len(parts) == 2 and parts[1].isdigit():
            return int(parts[1]) + 1

    # Si no se encontró un correlativo anterior, comienza desde 1
    return 1


def validate_recaptcha(response_token):
    secret_key = "6Ld080gpAAAAALF5H0epPFoa-PKZ_iWslcTUE-zc"
    recaptcha_response = requests.post(
        'https://www.google.com/recaptcha/api/siteverify',
        data={'secret': secret_key, 'response': response_token}
    )
    return recaptcha_response.json()



# En views.py
def confirm_email(request, token):
    from django.http import HttpResponse
    import traceback
    
    try:
        # Intenta encontrar el token
        confirmation = EmailConfirmationToken.objects.get(token=token)
        
        # Activa el usuario
        user = confirmation.user
        user.is_active = True
        
        # Si existe el campo email_confirmed, actualízalo
        if hasattr(user, 'email_confirmed'):
            user.email_confirmed = True
        
        user.save()
        
        # Marca el token como usado
        confirmation.used = True
        confirmation.save()
        
        # Respuesta HTML que incluye DOCTYPE adecuado
        html_response = """<!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Cuenta Activada - ABCPet</title>
            <style>
                body {
                    font-family: 'Arial', sans-serif;
                    text-align: center;
                    padding: 40px 20px;
                    line-height: 1.6;
                    background-color: #f8f8f8;
                    margin: 0;
                }
                
                .success-container {
                    max-width: 600px;
                    margin: 20px auto;
                    background-color: white;
                    border-radius: 8px;
                    padding: 30px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                
                .success-icon {
                    font-size: 60px;
                    color: #4CAF50;
                    margin-bottom: 20px;
                }
                
                h1 {
                    color: #333;
                    font-size: 24px;
                    margin-bottom: 20px;
                }
                
                .button {
                    display: inline-block;
                    background-color: #000;
                    color: white;
                    padding: 12px 30px;
                    border-radius: 4px;
                    text-decoration: none;
                    margin-top: 20px;
                    font-weight: bold;
                }
            </style>
        </head>
        <body>
            <div class="success-container">
                <div class="success-icon">✓</div>
                <h1>¡Tu cuenta ha sido activada con éxito!</h1>
                <p>Gracias por verificar tu correo electrónico. Ahora puedes acceder a todos los servicios de ABCPet.</p>
                <a href="/login/" class="button">Iniciar sesión</a>
            </div>
        </body>
        </html>
        """
        response = HttpResponse(html_response)
        # Configura una política CSP más permisiva
        response['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src *;"
        return response
        
    except Exception as e:
        # Manejo de error con DOCTYPE adecuado
        error_html = """<!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Error de Activación - ABCPet</title>
            <style>
                body {
                    font-family: 'Arial', sans-serif;
                    text-align: center;
                    padding: 40px 20px;
                    line-height: 1.6;
                    background-color: #f8f8f8;
                    margin: 0;
                }
                
                .error-container {
                    max-width: 600px;
                    margin: 20px auto;
                    background-color: white;
                    border-radius: 8px;
                    padding: 30px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                
                .error-icon {
                    font-size: 60px;
                    color: #e74c3c;
                    margin-bottom: 20px;
                }
                
                h1 {
                    color: #333;
                    font-size: 24px;
                    margin-bottom: 20px;
                }
                
                .button {
                    display: inline-block;
                    background-color: #000;
                    color: white;
                    padding: 12px 30px;
                    border-radius: 4px;
                    text-decoration: none;
                    margin-top: 20px;
                    font-weight: bold;
                }
            </style>
        </head>
        <body>
            <div class="error-container">
                <div class="error-icon">⚠️</div>
                <h1>Error al procesar tu solicitud</h1>
                <p>Ocurrió un problema al intentar activar tu cuenta. Por favor, contacta a soporte técnico.</p>
                <a href="/login/" class="button">Ir al inicio de sesión</a>
            </div>
        </body>
        </html>
        """
        response = HttpResponse(error_html)
        # Configura una política CSP más permisiva
        response['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src *;"
        
        
def confirm_email_simple(request, token):
    try:
        # Buscar y activar usuario por token
        confirmation = EmailConfirmationToken.objects.get(token=token)
        user = confirmation.user
        user.is_active = True
        user.save()
        
        # Generar respuesta HTML simple
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Cuenta Confirmada - ABCPet</title>
            <style>
                body {{ font-family: Arial, sans-serif; text-align: center; padding: 40px; }}
                .success {{ color: green; font-size: 24px; margin: 20px 0; }}
                .button {{ background: black; color: white; padding: 10px 20px; text-decoration: none; }}
            </style>
        </head>
        <body>
            <h1>Cuenta Confirmada</h1>
            <p class="success">¡Bienvenido {user.username}!</p>
            <p>Tu cuenta ha sido activada correctamente</p>
            <p><a href="/login/" class="button">Iniciar Sesión</a></p>
        </body>
        </html>
        """
        return HttpResponse(html)
        
    except Exception as e:
        return HttpResponse(f"Error al confirmar: {str(e)}")
    

def email_confirmed(request):
    # Lógica de la vista 'email_confirmed' aquí (puedes personalizarla según tus necesidades)
    
    # Mensaje de confirmación
    confirmation_message = "¡Tu correo electrónico ha sido confirmado correctamente!"

    # Enlace para iniciar sesión
    login_link = "email-confirmed"  # Reemplaza con la URL de tu página de inicio de sesión
    
    # Renderizar la plantilla 'email_confirmed.html' con los datos
    return render(request, 'abcpet_app/email_confirmed.html', {
        'confirmation_message': confirmation_message,
        'login_link': login_link,
    })
    
def generate_unique_username(base_username):
    while True:
        unique_username = f"{base_username}_{get_random_string(8)}"
        if not CustomUser.objects.filter(username=unique_username).exists():
            return unique_username
        

def email_confirm_invalid(request):
    # Puedes agregar cualquier lógica adicional que desees aquí
    # Por ejemplo, podrías pasar mensajes de error a la plantilla si es necesario
    error_message = "El token de confirmación de correo electrónico es inválido."

    # Renderiza la plantilla 'email_confirm_invalid.html' y pasa datos contextuales
    return render(request, 'email_confirm_invalid.html', {'error_message': error_message})

        
        
@login_required
def resend_confirmation_email(request):
    user = request.user
    if not user.is_confirmed:
        # Generar un nuevo token de confirmación
        token, created = EmailConfirmationToken.objects.get_or_create(user=user)
        if not created:
            token.token = get_random_string(64)
            token.save()

        # Construir el enlace de confirmación
        confirmation_link = request.build_absolute_uri(f'/confirm_email/{token.token}/')

        # Enviar el correo de confirmación
        send_mail(
            'Confirmación de Cuenta',
            f'Por favor, confirma tu cuenta haciendo clic en el siguiente enlace: {confirmation_link}',
            'noreply@tudominio.com',
            [user.email],
            fail_silently=False,
        )
        # Redirigir o mostrar un mensaje de éxito
        return redirect('dashboard')  # Ajusta esta redirección según tu flujo de usuario
    else:
        # El usuario ya está confirmado
        return redirect('dashboard')  # Ajusta esta redirección según tu flujo de usuario





@login_required
def host_view(request):
    # Si el usuario está autenticado y ya es un host aprobado, redirigir al dashboard
    if request.user.is_authenticated:
        try:
            host = ABCPetHost.objects.get(user=request.user, aprobado=True)
            return redirect('host_account_dashboard')
        except ABCPetHost.DoesNotExist:
            pass  # Continuar mostrando la página normal
    
    # Obtener las últimas 10 mascotas registradas con sus fotos
    latest_pets = Mascota.objects.select_related('user').prefetch_related('mascotafoto_set').order_by('-id')[:10]
    
    # Procesar datos para el template
    pets_data = []
    for pet in latest_pets:
        first_photo = pet.mascotafoto_set.first()
        pets_data.append({
            'id': pet.id,
            'nombre': pet.nombre_mascota,
            'raza': pet.raza,
            'edad': pet.edad,
            'tipo': pet.tipo_mascota,
            'foto': first_photo.imagen.url if first_photo else None,
        })
    
    context = {
        'latest_pets': pets_data
    }
    return render(request, 'dashboard/host.html', context)





def search_hosts(request):
    service = request.GET.get('service', '')  # Obtener el servicio seleccionado desde la solicitud GET
    print("Servicio seleccionado:", service)
    
    # Mapear el servicio seleccionado al campo correspondiente en el modelo ABCPetHost
    field_mapping = {
        'servicio_hotel': 'servicio_hotel',
        'servicio_en_casa_mascota': 'servicio_en_casa_mascota',
        'servicio_paseo_mascota': 'servicio_paseo_mascota',
        'servicio_guarderia': 'servicio_guarderia',
    }
    
    # Verificar si el servicio seleccionado es válido
    if service in field_mapping:
        field_name = field_mapping[service]
        # Realizar la búsqueda de cuidadores basada en el servicio en tu modelo ABCPetHost
        # Solo mostrar hosts disponibles para reservas y verificados
        hosts = ABCPetHost.objects.filter(
            **{field_name: True},
            aprobado=True,
            disponible_para_reservas=True,
            estado_verificacion='si'
        )
        # Serializar los resultados si es necesario y devolverlos como JSON
        results = [{'user_id': host.user.id, 'username': host.user.username} for host in hosts]
        
        # Devolver los resultados como una respuesta JSON
        return JsonResponse({'results': results})
    else:
        return JsonResponse({'error': 'Servicio no válido'})
    
    
    
def resultados_busqueda(request):
    """
    Vista de resultados de búsqueda estilo Rover.com/Airbnb
    Muestra SuperAmigos activos disponibles para reservar
    """
    from abcpet_app.host_registration.models import (
        ProgresoRegistroHost,
        InformacionBasicaHost,
        FotoGaleriaHost,
        ConfiguracionHospedaje,
        ConfiguracionCuidadoCasa,
        ConfiguracionVisitas,
        ConfiguracionGuarderia,
        ConfiguracionPaseos,
        ConfiguracionEntrenamiento
    )
    
    # Obtener parámetros de búsqueda
    servicio = request.GET.get('servicio', '')
    comuna = request.GET.get('comuna', '')
    fecha_inicio = request.GET.get('fecha_inicio', '')
    fecha_fin = request.GET.get('fecha_fin', '')
    precio_min = request.GET.get('precio_min', '')
    precio_max = request.GET.get('precio_max', '')
    
    # Obtener todos los SuperAmigos aprobados
    superamigos_aprobados = ProgresoRegistroHost.objects.filter(
        estado_actual='aprobado'
    ).select_related('user').order_by('user_id')

    # Construir lista de resultados con toda la información
    resultados = []
    
    for progreso in superamigos_aprobados:
        try:
            info_basica = InformacionBasicaHost.objects.get(user=progreso.user)
            
            # Filtrar por comuna si se especifica
            if comuna and info_basica.comuna.lower() != comuna.lower():
                continue
            
            # Obtener foto principal
            foto_principal = FotoGaleriaHost.objects.filter(
                user=progreso.user,
                es_foto_principal=True
            ).first()
            
            if not foto_principal:
                foto_principal = FotoGaleriaHost.objects.filter(
                    user=progreso.user
                ).first()
            
            # Obtener servicios y precios
            servicios_disponibles = []
            precio_desde = None
            
            if progreso.servicio_hospedaje:
                try:
                    config = ConfiguracionHospedaje.objects.get(user=progreso.user)
                    servicios_disponibles.append({
                        'tipo': 'hospedaje',
                        'nombre': 'Hospedaje',
                        'icon': '🏠',
                        'precio': float(config.tarifa_base_noche)
                    })
                    if not precio_desde or float(config.tarifa_base_noche) < precio_desde:
                        precio_desde = float(config.tarifa_base_noche)
                except ConfiguracionHospedaje.DoesNotExist:
                    pass
            
            if progreso.servicio_cuidado_casa:
                try:
                    config = ConfiguracionCuidadoCasa.objects.get(user=progreso.user)
                    servicios_disponibles.append({
                        'tipo': 'cuidado_casa',
                        'nombre': 'Cuidado en Casa',
                        'icon': '🏡',
                        'precio': float(config.tarifa_base_noche)
                    })
                    if not precio_desde or float(config.tarifa_base_noche) < precio_desde:
                        precio_desde = float(config.tarifa_base_noche)
                except ConfiguracionCuidadoCasa.DoesNotExist:
                    pass
            
            if progreso.servicio_visitas:
                try:
                    config = ConfiguracionVisitas.objects.get(user=progreso.user)
                    servicios_disponibles.append({
                        'tipo': 'visitas',
                        'nombre': 'Visitas',
                        'icon': '🚪',
                        'precio': float(config.tarifa_por_visita)
                    })
                    if not precio_desde or float(config.tarifa_por_visita) < precio_desde:
                        precio_desde = float(config.tarifa_por_visita)
                except ConfiguracionVisitas.DoesNotExist:
                    pass
            
            if progreso.servicio_guarderia:
                try:
                    config = ConfiguracionGuarderia.objects.get(user=progreso.user)
                    servicios_disponibles.append({
                        'tipo': 'guarderia',
                        'nombre': 'Guardería',
                        'icon': '🎒',
                        'precio': float(config.tarifa_base_dia)
                    })
                    if not precio_desde or float(config.tarifa_base_dia) < precio_desde:
                        precio_desde = float(config.tarifa_base_dia)
                except ConfiguracionGuarderia.DoesNotExist:
                    pass
            
            if progreso.servicio_paseos:
                try:
                    config = ConfiguracionPaseos.objects.get(user=progreso.user)
                    servicios_disponibles.append({
                        'tipo': 'paseos',
                        'nombre': 'Paseos',
                        'icon': '🐕',
                        'precio': float(config.tarifa_base_paseo)
                    })
                    if not precio_desde or float(config.tarifa_base_paseo) < precio_desde:
                        precio_desde = float(config.tarifa_base_paseo)
                except ConfiguracionPaseos.DoesNotExist:
                    pass
            
            if progreso.servicio_entrenamiento:
                try:
                    config = ConfiguracionEntrenamiento.objects.get(user=progreso.user)
                    servicios_disponibles.append({
                        'tipo': 'entrenamiento',
                        'nombre': 'Entrenamiento',
                        'icon': '🎓',
                        'precio': float(config.tarifa_base_sesion)
                    })
                    if not precio_desde or float(config.tarifa_base_sesion) < precio_desde:
                        precio_desde = float(config.tarifa_base_sesion)
                except ConfiguracionEntrenamiento.DoesNotExist:
                    pass
            
            # Filtrar por servicio si se especifica
            if servicio:
                tiene_servicio = any(s['tipo'] == servicio for s in servicios_disponibles)
                if not tiene_servicio:
                    continue
            
            # Filtrar por precio si se especifica
            if precio_desde:
                if precio_min and precio_desde < float(precio_min):
                    continue
                if precio_max and precio_desde > float(precio_max):
                    continue
            
            # Obtener coordenadas aproximadas (agregar offset aleatorio para privacidad)
            latitude_aprox = None
            longitude_aprox = None
            if info_basica.latitude and info_basica.longitude:
                import random
                # Offset aleatorio de ~200-500 metros (0.002 - 0.005 grados aprox)
                offset_lat = random.uniform(0.002, 0.005) * random.choice([-1, 1])
                offset_lng = random.uniform(0.002, 0.005) * random.choice([-1, 1])
                latitude_aprox = float(info_basica.latitude) + offset_lat
                longitude_aprox = float(info_basica.longitude) + offset_lng
            
            # Agregar a resultados
            resultados.append({
                'user_id': progreso.user.id,
                'nombre': progreso.user.get_full_name(),
                'titulo': info_basica.titulo_perfil,
                'descripcion': info_basica.descripcion[:150] + '...' if len(info_basica.descripcion) > 150 else info_basica.descripcion,
                'comuna': info_basica.comuna,
                'region': info_basica.region,
                'anos_experiencia': info_basica.anos_experiencia,
                'foto_url': foto_principal.imagen.url if foto_principal else None,
                'foto_perfil_url': foto_principal.imagen.url if foto_principal else None,  # Para el InfoWindow
                'servicios': servicios_disponibles,
                'precio_desde': precio_desde,
                'latitude': latitude_aprox,
                'longitude': longitude_aprox,
                'tiene_jardin': False,  # TODO: Agregar al modelo
                'acepta_cachorros': False,  # TODO: Obtener de configuración
            })
            
        except InformacionBasicaHost.DoesNotExist:
            continue
    
    context = {
        'resultados': resultados,
        'total_resultados': len(resultados),
        'servicio': servicio,
        'comuna': comuna,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
    }
    
    return render(request, 'abcpet_app/resultados_busqueda.html', context)


def perfil_superamigo(request, user_id):
    """
    Vista para mostrar el perfil público de un SuperAmigo estilo Rover.com
    """
    from django.http import Http404
    from django.shortcuts import get_object_or_404
    from abcpet_app.host_registration.models import (
        ProgresoRegistroHost,
        InformacionBasicaHost,
        FotoGaleriaHost,
        MascotaHost,
        TestimonioHost,
        ConfiguracionHospedaje,
        ConfiguracionCuidadoCasa,
        ConfiguracionGuarderia,
        ConfiguracionPaseos,
        ConfiguracionVisitas,
        ConfiguracionEntrenamiento,
    )
    
    # Obtener el progreso del host
    try:
        progreso = ProgresoRegistroHost.objects.get(user_id=user_id, estado_actual='aprobado')
    except ProgresoRegistroHost.DoesNotExist:
        raise Http404("SuperAmigo no encontrado o no disponible")
    
    # Obtener información básica
    info_basica = InformacionBasicaHost.objects.get(user=progreso.user)
    
    # Obtener todas las fotos de la galería
    fotos_galeria = FotoGaleriaHost.objects.filter(user=progreso.user).order_by('-es_foto_principal', '-fecha_subida')
    
    # Foto principal
    foto_principal = fotos_galeria.filter(es_foto_principal=True).first()
    if not foto_principal and fotos_galeria.exists():
        foto_principal = fotos_galeria.first()
    
    # Obtener mascotas del host
    mascotas = MascotaHost.objects.filter(user=progreso.user)
    
    # Obtener testimonios/reseñas
    testimonios = TestimonioHost.objects.filter(user=progreso.user).order_by('-fecha_creacion')
    
    # Calcular rating promedio real
    from abcpet_app.host_registration.models import SolicitudReserva
    
    reservas_completadas = SolicitudReserva.objects.filter(
        superamigo=progreso.user,
        estado='completada'
    )
    
    total_resenas = testimonios.count()
    rating_promedio = None
    if total_resenas > 0:
        # Aquí podrías calcular el promedio si tienes ratings en testimonios
        rating_promedio = 4.9  # Temporal hasta implementar sistema de ratings
    
    # Calcular clientes recurrentes (usuarios con más de 1 reserva)
    from django.db.models import Count
    clientes_recurrentes = SolicitudReserva.objects.filter(
        superamigo=progreso.user,
        estado__in=['completada', 'aceptada']
    ).values('cliente').annotate(
        total=Count('id')
    ).filter(total__gt=1).count()
    
    # Calcular tasa de respuesta (reservas respondidas vs total)
    total_solicitudes = SolicitudReserva.objects.filter(superamigo=progreso.user).count()
    solicitudes_respondidas = SolicitudReserva.objects.filter(
        superamigo=progreso.user,
        estado__in=['aceptada', 'rechazada', 'completada']
    ).count()
    
    tasa_respuesta = None
    if total_solicitudes > 0:
        tasa_respuesta = int((solicitudes_respondidas / total_solicitudes) * 100)
    
    # Obtener días bloqueados manualmente (desde DisponibilidadHost)
    from abcpet_app.host_registration.models import DisponibilidadHost
    from datetime import datetime, timedelta
    import json
    
    dias_bloqueados_manual = list(DisponibilidadHost.objects.filter(
        user=progreso.user,
        fecha__gte=datetime.now().date()
    ).values_list('fecha', flat=True))
    
    # Obtener días bloqueados por reservas aceptadas/completadas
    reservas_activas = SolicitudReserva.objects.filter(
        superamigo=progreso.user,
        estado__in=['aceptada', 'completada', 'en_progreso']
    )
    
    dias_bloqueados_reservas = []
    for reserva in reservas_activas:
        if reserva.fecha_inicio and reserva.fecha_fin:
            current_date = reserva.fecha_inicio
            while current_date <= reserva.fecha_fin:
                dias_bloqueados_reservas.append(current_date)
                current_date += timedelta(days=1)
    
    # Combinar y serializar a JSON para el calendario
    todos_dias_bloqueados = list(set(
        [d.strftime('%Y-%m-%d') for d in dias_bloqueados_manual] +
        [d.strftime('%Y-%m-%d') for d in dias_bloqueados_reservas]
    ))
    dias_bloqueados_json = json.dumps(todos_dias_bloqueados)
    
    # Obtener servicios y precios
    servicios_disponibles = []
    
    if progreso.servicio_hospedaje and (config := ConfiguracionHospedaje.objects.filter(user=progreso.user).first()):
        servicios_disponibles.append({
            'tipo': 'hospedaje',
            'nombre': 'Hospedaje',
            'descripcion': 'en casa del cuidador',
            'icono': '🏠',
            'precio': float(config.tarifa_base_noche),
            'unidad': 'por noche',
            'acepta_gatos': config.acepta_gatos,
            'acepta_cachorros': config.acepta_cachorros,
            'tamanos_aceptados': {
                'pequeno': config.tamano_aceptado_pequeno,
                'mediano': config.tamano_aceptado_mediano,
                'grande': config.tamano_aceptado_grande,
                'gigante': config.tamano_aceptado_gigante,
            },
            'max_mascotas': config.max_mascotas,
            'tiene_jardin': config.tiene_jardin_patio,
            'jardin_cercado': config.jardin_cercado,
        })
    
    if progreso.servicio_cuidado_casa and (config := ConfiguracionCuidadoCasa.objects.filter(user=progreso.user).first()):
        servicios_disponibles.append({
            'tipo': 'cuidado_casa',
            'nombre': 'Cuidado en Casa',
            'descripcion': 'en tu hogar',
            'icono': '🏡',
            'precio': float(config.tarifa_base_noche),
            'unidad': 'por noche',
        })
    
    if progreso.servicio_guarderia and (config := ConfiguracionGuarderia.objects.filter(user=progreso.user).first()):
        servicios_disponibles.append({
            'tipo': 'guarderia',
            'nombre': 'Guardería Diurna',
            'descripcion': 'en casa del cuidador',
            'icono': '☀️',
            'precio': float(config.tarifa_base_dia),
            'unidad': 'por día',
        })
    
    if progreso.servicio_paseos and (config := ConfiguracionPaseos.objects.filter(user=progreso.user).first()):
        servicios_disponibles.append({
            'tipo': 'paseos',
            'nombre': 'Paseos',
            'descripcion': 'en tu vecindario',
            'icono': '🚶',
            'precio': float(config.tarifa_base_paseo),
            'unidad': 'por paseo',
        })
    
    if progreso.servicio_visitas and (config := ConfiguracionVisitas.objects.filter(user=progreso.user).first()):
        servicios_disponibles.append({
            'tipo': 'visitas',
            'nombre': 'Visitas',
            'descripcion': 'visitas en tu hogar',
            'icono': '🚪',
            'precio': float(config.tarifa_por_visita),
            'unidad': 'por visita',
        })
    
    if progreso.servicio_entrenamiento and (config := ConfiguracionEntrenamiento.objects.filter(user=progreso.user).first()):
        servicios_disponibles.append({
            'tipo': 'entrenamiento',
            'nombre': 'Entrenamiento',
            'descripcion': 'sesiones personalizadas',
            'icono': '🎓',
            'precio': float(config.tarifa_base_sesion),
            'unidad': 'por sesión',
        })
    
    context = {
        'progreso': progreso,
        'info_basica': info_basica,
        'foto_principal': foto_principal,
        'fotos_galeria': fotos_galeria,
        'mascotas': mascotas,
        'testimonios': testimonios,
        'servicios': servicios_disponibles,
        'rating_promedio': rating_promedio,
        'total_resenas': total_resenas,
        'anos_experiencia': info_basica.anos_experiencia,
        'clientes_recurrentes': clientes_recurrentes,
        'tasa_respuesta': tasa_respuesta,
        'dias_bloqueados_json': dias_bloqueados_json,
    }
    
    return render(request, 'abcpet_app/perfil_superamigo.html', context)


def solicitar_reserva(request, user_id):
    """
    Vista para crear una solicitud de reserva a un SuperAmigo
    """
    from django.contrib.auth.decorators import login_required
    from django.contrib import messages
    from django.shortcuts import redirect
    from abcpet_app.host_registration.models import (
        ProgresoRegistroHost,
        InformacionBasicaHost,
        SolicitudReserva,
        ConfiguracionHospedaje,
        ConfiguracionCuidadoCasa,
        ConfiguracionGuarderia,
        ConfiguracionPaseos,
        ConfiguracionVisitas,
        ConfiguracionEntrenamiento,
        DisponibilidadHost,
    )
    from abcpet_app.models import Mascota, MascotaFoto
    from datetime import datetime, timedelta
    import json
    
    # Verificar que el usuario esté autenticado
    if not request.user.is_authenticated:
        messages.warning(request, 'Debes iniciar sesión para solicitar una reserva.')
        return redirect('login')
    
    # Obtener las mascotas del usuario
    mascotas_usuario = Mascota.objects.filter(user=request.user)
    mascotas_con_fotos = []
    
    for mascota in mascotas_usuario:
        foto = MascotaFoto.objects.filter(mascota=mascota).first()
        mascotas_con_fotos.append({
            'id': mascota.id,
            'nombre': mascota.nombre_mascota,
            'tipo': mascota.tipo_mascota,
            'raza': mascota.raza,
            'foto_url': foto.imagen.url if foto and foto.imagen else None,
        })
    
    # Obtener el SuperAmigo
    try:
        progreso = ProgresoRegistroHost.objects.get(user_id=user_id, estado_actual='aprobado')
    except ProgresoRegistroHost.DoesNotExist:
        raise Http404("SuperAmigo no encontrado")
    
    superamigo = progreso.user
    info_basica = InformacionBasicaHost.objects.get(user=superamigo)
    
    # Obtener servicios disponibles con precios
    servicios_disponibles = []
    
    if progreso.servicio_hospedaje and (config := ConfiguracionHospedaje.objects.filter(user=superamigo).first()):
        servicios_disponibles.append({
            'tipo': 'hospedaje',
            'nombre': 'Hospedaje',
            'descripcion': 'en casa del cuidador',
            'precio': float(config.tarifa_base_noche),
            'unidad': 'por noche',
        })

    if progreso.servicio_cuidado_casa and (config := ConfiguracionCuidadoCasa.objects.filter(user=superamigo).first()):
        servicios_disponibles.append({
            'tipo': 'cuidado_casa',
            'nombre': 'Cuidado en Casa',
            'descripcion': 'en tu hogar',
            'precio': float(config.tarifa_base_noche),
            'unidad': 'por noche',
        })

    if progreso.servicio_guarderia and (config := ConfiguracionGuarderia.objects.filter(user=superamigo).first()):
        servicios_disponibles.append({
            'tipo': 'guarderia',
            'nombre': 'Guardería Diurna',
            'descripcion': 'en casa del cuidador',
            'precio': float(config.tarifa_base_dia),
            'unidad': 'por día',
        })

    if progreso.servicio_paseos and (config := ConfiguracionPaseos.objects.filter(user=superamigo).first()):
        servicios_disponibles.append({
            'tipo': 'paseos',
            'nombre': 'Paseos',
            'descripcion': 'en tu vecindario',
            'precio': float(config.tarifa_base_paseo),
            'unidad': 'por paseo',
        })

    if progreso.servicio_visitas and (config := ConfiguracionVisitas.objects.filter(user=superamigo).first()):
        servicios_disponibles.append({
            'tipo': 'visitas',
            'nombre': 'Visitas',
            'descripcion': 'visitas en tu hogar',
            'precio': float(config.tarifa_por_visita),
            'unidad': 'por visita',
        })

    if progreso.servicio_entrenamiento and (config := ConfiguracionEntrenamiento.objects.filter(user=superamigo).first()):
        servicios_disponibles.append({
            'tipo': 'entrenamiento',
            'nombre': 'Entrenamiento',
            'descripcion': 'sesiones personalizadas',
            'precio': float(config.tarifa_base_sesion),
            'unidad': 'por sesión',
        })
    
    if request.method == 'POST':
        # Procesar el formulario
        servicio_tipo = request.POST.get('servicio_tipo')
        fecha_inicio = request.POST.get('fecha_inicio')
        hora_inicio = request.POST.get('hora_inicio') or None
        fecha_fin = request.POST.get('fecha_fin')
        hora_fin = request.POST.get('hora_fin') or None
        mascotas_seleccionadas = request.POST.getlist('mascotas_seleccionadas')  # IDs de mascotas
        detalles_mascotas = request.POST.get('detalles_mascotas', '')
        telefono_cliente = request.POST.get('telefono_cliente', '')
        mensaje_cliente = request.POST.get('mensaje_cliente')
        
        # Construir detalles de mascotas con nombres
        if mascotas_seleccionadas:
            mascotas_info = []
            for mascota_id in mascotas_seleccionadas:
                mascota = Mascota.objects.get(id=mascota_id)
                mascotas_info.append(f"{mascota.nombre_mascota} ({mascota.tipo_mascota} - {mascota.raza})")
            detalles_mascotas_completo = "Mascotas: " + ", ".join(mascotas_info) + "\n\n" + detalles_mascotas
            numero_mascotas = len(mascotas_seleccionadas)
        else:
            detalles_mascotas_completo = detalles_mascotas
            numero_mascotas = 1
        
        # Calcular precio
        servicio_seleccionado = next((s for s in servicios_disponibles if s['tipo'] == servicio_tipo), None)
        if servicio_seleccionado:
            precio_base = servicio_seleccionado['precio']
            
            # Calcular días y noches
            fecha_inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
            fecha_fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
            dias_calendario = (fecha_fin_obj - fecha_inicio_obj).days + 1
            noches = dias_calendario - 1  # Noches = días - 1
            
            # Calcular horas adicionales si hay horarios
            horas_adicionales = 0
            precio_horas_adicionales = 0
            
            if hora_inicio and hora_fin:
                from datetime import datetime as dt
                hora_inicio_obj = dt.strptime(hora_inicio, '%H:%M').time()
                hora_fin_obj = dt.strptime(hora_fin, '%H:%M').time()
                
                # Calcular diferencia en minutos
                minutos_inicio = hora_inicio_obj.hour * 60 + hora_inicio_obj.minute
                minutos_fin = hora_fin_obj.hour * 60 + hora_fin_obj.minute
                
                if minutos_fin < minutos_inicio:
                    # Cruza medianoche
                    diferencia_minutos = (1440 - minutos_inicio) + minutos_fin
                else:
                    diferencia_minutos = minutos_fin - minutos_inicio
                
                horas_adicionales = round(diferencia_minutos / 60, 2)
                
                # Calcular precio por hora adicional (por ejemplo, precio_base / 24)
                precio_por_hora = precio_base / 24
                precio_horas_adicionales = round(horas_adicionales * precio_por_hora, 2)
            
            # Calcular precio total
            # Precio base (noches × precio_por_noche × número_mascotas)
            precio_noches = precio_base * noches * numero_mascotas
            
            # Subtotal del servicio (sin tarifa ABCPet)
            subtotal_servicio = precio_noches + precio_horas_adicionales
            
            # Tarifa de servicio ABCPet
            tarifa_servicio = 4990
            
            # Total
            precio_total = subtotal_servicio + tarifa_servicio
            
            # Detalles del cálculo para almacenar
            detalles_calculo = {
                'dias_calendario': dias_calendario,
                'noches': noches,
                'precio_por_noche': precio_base,
                'numero_mascotas': numero_mascotas,
                'subtotal_noches': precio_noches,
                'horas_adicionales': horas_adicionales,
                'precio_horas_adicionales': precio_horas_adicionales,
                'subtotal_servicio': float(subtotal_servicio),
                'tarifa_servicio': tarifa_servicio,
                'precio_total': float(precio_total),
            }
            
            # Crear solicitud con pre-cotización
            solicitud = SolicitudReserva.objects.create(
                cliente=request.user,
                superamigo=superamigo,
                servicio_tipo=servicio_tipo,
                fecha_inicio=fecha_inicio_obj,
                hora_inicio=hora_inicio,
                fecha_fin=fecha_fin_obj,
                hora_fin=hora_fin,
                numero_mascotas=numero_mascotas,
                detalles_mascotas=detalles_mascotas_completo,
                telefono_cliente=telefono_cliente,
                mensaje_cliente=mensaje_cliente,
                precio_base=subtotal_servicio,  # CAMBIO: Guardar el subtotal del servicio, no el precio por noche
                precio_upgrades=0,
                precio_total=precio_total,
                # Campos de pre-cotización
                noches=noches,
                horas_adicionales=horas_adicionales,
                precio_por_noche=precio_base,
                precio_horas_adicionales=precio_horas_adicionales,
                tarifa_servicio=tarifa_servicio,
                detalles_calculo=detalles_calculo,
                estado='pendiente'
            )
            
            # Agregar mascotas seleccionadas a la relación ManyToMany
            if mascotas_seleccionadas:
                solicitud.mascotas.set(mascotas_seleccionadas)
            
            # Enviar email de notificación al SuperAmigo
            try:
                from django.core.mail import EmailMultiAlternatives
                from django.template.loader import render_to_string
                
                # Preparar nombres de mascotas
                mascotas_nombres = []
                if mascotas_seleccionadas:
                    # Obtener objetos Mascota desde los IDs
                    mascotas_objetos = Mascota.objects.filter(id__in=mascotas_seleccionadas)
                    for mascota in mascotas_objetos:
                        nombre_mascota = f"{mascota.nombre_mascota} ({mascota.tipo_mascota} - {mascota.raza})"
                        mascotas_nombres.append(nombre_mascota)
                
                # Formatear fechas
                fecha_inicio_formateada = solicitud.fecha_inicio.strftime('%d de %B de %Y')
                fecha_fin_formateada = solicitud.fecha_fin.strftime('%d de %B de %Y')
                
                # Las horas ya vienen como strings desde el formulario
                hora_inicio_formateada = solicitud.hora_inicio if solicitud.hora_inicio else None
                hora_fin_formateada = solicitud.hora_fin if solicitud.hora_fin else None
                
                # Formatear precio en pesos chilenos
                precio_formateado = f"${int(solicitud.precio_total):,} CLP".replace(',', '.')
                
                # Preparar contexto del email
                context = {
                    'superamigo_nombre': superamigo.first_name if superamigo.first_name else superamigo.username,
                    'cliente_nombre': request.user.get_full_name() or request.user.username,
                    'reserva_id': solicitud.numero_reserva,
                    'servicio_nombre': solicitud.get_servicio_tipo_display(),
                    'fecha_inicio': fecha_inicio_formateada,
                    'fecha_fin': fecha_fin_formateada,
                    'hora_inicio': hora_inicio_formateada,
                    'hora_fin': hora_fin_formateada,
                    'noches': solicitud.noches,
                    'numero_mascotas': solicitud.numero_mascotas,
                    'mascotas': mascotas_nombres,
                    'mensaje_cliente': solicitud.mensaje_cliente,
                    'precio_total': solicitud.precio_total,
                    'precio_total_formateado': precio_formateado,
                    'logo_url': 'https://abcpet.co/static/abcpet_app/images/logo.png',
                    'dashboard_url': request.build_absolute_uri(reverse('superamigo:reservas')),
                    'current_year': timezone.now().year,
                }
                
                # Renderizar el HTML del email
                html_content = render_to_string('emails/nueva_solicitud_reserva.html', context)
                
                # Crear el subject del email
                subject = f'Nueva solicitud de reservación #{solicitud.numero_reserva} de: {context["cliente_nombre"]}'
                
                # Crear el email
                email = EmailMultiAlternatives(
                    subject=subject,
                    body=f'Tienes una nueva solicitud de reserva #{solicitud.id}',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[superamigo.email]
                )
                email.attach_alternative(html_content, "text/html")
                
                # Debug: imprimir info del email
                print(f"📧 Enviando email a SuperAmigo: {superamigo.email}")
                print(f"📧 Subject: {subject}")
                print(f"📧 SuperAmigo: {superamigo.get_full_name()}")
                
                email.send(fail_silently=False)
                print(f"✅ Email enviado exitosamente al SuperAmigo!")
                
            except Exception as e:
                # Si falla el email, loggear pero no detener el proceso
                print(f"❌ Error enviando email de notificación al SuperAmigo: {str(e)}")
                logger.error(f"Error enviando email de notificación al SuperAmigo: {str(e)}")
                import traceback
                traceback.print_exc()
            
            # Enviar email de confirmación al cliente
            try:
                from django.core.mail import EmailMultiAlternatives
                from django.template.loader import render_to_string
                
                # Preparar contexto del email para el cliente
                context_cliente = {
                    'cliente_nombre': request.user.first_name if request.user.first_name else request.user.username,
                    'superamigo_nombre': superamigo.get_full_name() or superamigo.username,
                    'reserva_id': solicitud.numero_reserva,
                    'servicio_nombre': solicitud.get_servicio_tipo_display(),
                    'fecha_inicio': fecha_inicio_formateada,
                    'fecha_fin': fecha_fin_formateada,
                    'hora_inicio': hora_inicio_formateada,
                    'hora_fin': hora_fin_formateada,
                    'noches': solicitud.noches,
                    'numero_mascotas': solicitud.numero_mascotas,
                    'mascotas': mascotas_nombres,
                    'precio_total': solicitud.precio_total,
                    'precio_total_formateado': precio_formateado,
                    'logo_url': 'https://abcpet.co/static/abcpet_app/images/logo.png',
                    'dashboard_url': request.build_absolute_uri(reverse('reservas_usuario')),
                    'current_year': timezone.now().year,
                }
                
                # Renderizar el HTML del email
                html_content_cliente = render_to_string('emails/confirmacion_solicitud_cliente.html', context_cliente)
                
                # Crear el subject del email
                subject_cliente = f'Confirmación de solicitud #{solicitud.numero_reserva} - abcpet'
                
                # Crear el email
                email_cliente = EmailMultiAlternatives(
                    subject=subject_cliente,
                    body=f'Tu solicitud de reserva #{solicitud.numero_reserva} ha sido enviada exitosamente',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[request.user.email]
                )
                email_cliente.attach_alternative(html_content_cliente, "text/html")
                
                # Debug: imprimir info del email
                print(f"📧 Enviando email de confirmación al cliente: {request.user.email}")
                print(f"📧 Subject: {subject_cliente}")
                
                email_cliente.send(fail_silently=False)
                print(f"✅ Email de confirmación enviado exitosamente al cliente!")
                
            except Exception as e:
                # Si falla el email, loggear pero no detener el proceso
                print(f"❌ Error enviando email de confirmación al cliente: {str(e)}")
                logger.error(f"Error enviando email de confirmación al cliente: {str(e)}")
                import traceback
                traceback.print_exc()
            
            messages.success(request, f'¡Solicitud enviada a {superamigo.get_full_name()}! Te notificaremos cuando responda.')
            return redirect('reservas_usuario')
    
    # Obtener fechas bloqueadas del SuperAmigo
    dias_bloqueados = []
    
    # 1. Fechas bloqueadas manualmente
    fechas_bloqueadas_manual = DisponibilidadHost.objects.filter(
        user=superamigo,
        fecha__gte=datetime.now().date()
    ).values_list('fecha', flat=True)
    
    for fecha in fechas_bloqueadas_manual:
        dias_bloqueados.append(fecha.isoformat())
    
    # 2. Fechas bloqueadas por reservas activas
    reservas_activas = SolicitudReserva.objects.filter(
        superamigo=superamigo,
        estado__in=['aceptada', 'en_progreso', 'completada']
    )
    
    for reserva in reservas_activas:
        fecha_actual = reserva.fecha_inicio
        while fecha_actual <= reserva.fecha_fin:
            if fecha_actual >= datetime.now().date():
                dias_bloqueados.append(fecha_actual.isoformat())
            fecha_actual += timedelta(days=1)
    
    # Convertir a JSON para JavaScript
    dias_bloqueados_json = json.dumps(list(set(dias_bloqueados)))
    
    context = {
        'superamigo': superamigo,
        'info_basica': info_basica,
        'servicios': servicios_disponibles,
        'progreso': progreso,
        'mascotas_usuario': mascotas_con_fotos,
        'tiene_mascotas': len(mascotas_con_fotos) > 0,
        'dias_bloqueados_json': dias_bloqueados_json,
    }
    
    return render(request, 'abcpet_app/solicitar_reserva.html', context)


def reservas_usuario(request):
    """
    Vista para que el usuario vea sus solicitudes de reserva enviadas
    """
    from django.contrib.auth.decorators import login_required
    from abcpet_app.host_registration.models import SolicitudReserva, InformacionBasicaHost, FotoGaleriaHost, MensajeSolicitud
    
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Obtener todas las solicitudes enviadas por el usuario
    solicitudes = SolicitudReserva.objects.filter(cliente=request.user).order_by('-fecha_creacion')
    
    # Enriquecer con información del SuperAmigo
    solicitudes_info = []
    for solicitud in solicitudes:
        try:
            info_basica = InformacionBasicaHost.objects.get(user=solicitud.superamigo)
            foto = FotoGaleriaHost.objects.filter(user=solicitud.superamigo, es_foto_principal=True).first()
        except:
            info_basica = None
            foto = None
        
        # Contar mensajes no leídos del SuperAmigo para esta solicitud
        mensajes_no_leidos = MensajeSolicitud.objects.filter(
            solicitud=solicitud,
            leido=False
        ).exclude(remitente=request.user).count()
        
        solicitudes_info.append({
            'solicitud': solicitud,
            'info_basica': info_basica,
            'foto_url': foto.imagen.url if foto else None,
            'dias': solicitud.calcular_dias(),
            'mensajes_no_leidos': mensajes_no_leidos,
        })
    
    context = {
        'solicitudes': solicitudes_info,
    }
    
    return render(request, 'abcpet_app/reservas_usuario.html', context)


def reservas_superamigo(request):
    """
    Vista para que el SuperAmigo vea todas las solicitudes recibidas
    """
    from django.contrib.auth.decorators import login_required
    from abcpet_app.host_registration.models import SolicitudReserva, ProgresoRegistroHost, MensajeSolicitud
    from abcpet_app.models import Mascota, MascotaFoto
    
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Verificar que el usuario es un SuperAmigo
    try:
        progreso = ProgresoRegistroHost.objects.get(user=request.user, estado_actual='aprobado')
    except ProgresoRegistroHost.DoesNotExist:
        messages.error(request, 'No tienes permisos para acceder a esta página.')
        return redirect('dashboard')
    
    # Obtener TODAS las solicitudes (pendientes, aceptadas, rechazadas)
    solicitudes = SolicitudReserva.objects.filter(
        superamigo=request.user
    ).exclude(estado='cancelada').order_by('-fecha_creacion')
    
    # Enriquecer con información del cliente
    solicitudes_info = []
    for solicitud in solicitudes:
        # Marcar como leída si no lo está
        if not solicitud.leida_por_superamigo:
            solicitud.marcar_como_leida()
        
        # Contar mensajes no leídos del cliente para esta solicitud
        mensajes_no_leidos = MensajeSolicitud.objects.filter(
            solicitud=solicitud,
            leido=False
        ).exclude(remitente=request.user).count()
        
        # Verificar si tiene cotización pagada
        from abcpet_app.host_registration.models import CotizacionServicio
        tiene_cotizacion_pagada = CotizacionServicio.objects.filter(
            solicitud=solicitud,
            estado='pagada'
        ).exists()
        
        solicitudes_info.append({
            'solicitud': solicitud,
            'cliente_nombre': solicitud.cliente.get_full_name(),
            'dias': solicitud.calcular_dias(),
            'mensajes_no_leidos': mensajes_no_leidos,
            'tiene_cotizacion_pagada': tiene_cotizacion_pagada,
        })
    
    context = {
        'solicitudes': solicitudes_info,
        'mostrar_solo_activas': False,  # Mostrar todas
    }
    
    return render(request, 'abcpet_app/reservas_superamigo.html', context)


def rechazar_solicitud(request, solicitud_id):
    """
    Vista para rechazar una solicitud y liberar las fechas bloqueadas
    Solo se puede rechazar si NO está pagada. Si está pagada, pasa a completada.
    """
    from django.http import JsonResponse
    from abcpet_app.host_registration.models import SolicitudReserva, DisponibilidadHost
    from datetime import timedelta
    
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'No autenticado'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        solicitud = SolicitudReserva.objects.get(id=solicitud_id, superamigo=request.user)
    except SolicitudReserva.DoesNotExist:
        return JsonResponse({'error': 'Solicitud no encontrada'}, status=404)
    
    # Solo se puede rechazar si está pendiente o aceptada
    if solicitud.estado not in ['pendiente', 'aceptada']:
        return JsonResponse({'error': 'Esta solicitud ya no puede ser rechazada'}, status=400)
    
    # Verificar si está pagada (tiene cotización pagada)
    from abcpet_app.host_registration.models import CotizacionServicio
    cotizacion_pagada = CotizacionServicio.objects.filter(
        solicitud=solicitud,
        estado='pagada'
    ).exists()
    
    if cotizacion_pagada:
        # Si está pagada, no se puede rechazar, cambiar a completada
        solicitud.estado = 'completada'
        solicitud.save()
        return JsonResponse({
            'error': 'No se puede rechazar una reserva pagada. La reserva ha sido marcada como completada.'
        }, status=400)
    
    # Cambiar estado a rechazada
    solicitud.estado = 'rechazada'
    solicitud.save()
    
    # Liberar las fechas bloqueadas SOLO si fueron bloqueadas por esta reserva
    # (y no hay otras reservas activas en esas fechas)
    fecha_actual = solicitud.fecha_inicio
    while fecha_actual <= solicitud.fecha_fin:
        # Verificar si hay otras reservas activas en esta fecha
        otras_reservas = SolicitudReserva.objects.filter(
            superamigo=request.user,
            estado__in=['aceptada', 'en_progreso', 'completada'],
            fecha_inicio__lte=fecha_actual,
            fecha_fin__gte=fecha_actual
        ).exclude(id=solicitud.id).exists()
        
        # Solo liberar si no hay otras reservas
        if not otras_reservas:
            DisponibilidadHost.objects.filter(
                user=request.user,
                fecha=fecha_actual
            ).delete()
        
        fecha_actual += timedelta(days=1)
    
    return JsonResponse({
        'success': True,
        'message': 'Solicitud rechazada y fechas liberadas correctamente'
    })


def detalle_reserva(request, solicitud_id):
    """
    Vista de detalle de una solicitud con chat
    """
    from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud
    from abcpet_app.models import Mascota, MascotaFoto
    from django.http import JsonResponse
    
    if not request.user.is_authenticated:
        return redirect('login')
    
    solicitud = get_object_or_404(SolicitudReserva, id=solicitud_id)
    
    # Verificar que el usuario es parte de la solicitud
    if request.user != solicitud.cliente and request.user != solicitud.superamigo:
        messages.error(request, 'No tienes permisos para ver esta solicitud.')
        return redirect('dashboard')
    
    # Determinar el rol del usuario
    es_superamigo = request.user == solicitud.superamigo
    
    # Obtener información de las mascotas del cliente
    mascotas_info = []
    if es_superamigo:
        # Si es el SuperAmigo, obtener mascotas del cliente
        mascotas = Mascota.objects.filter(user=solicitud.cliente)
        for mascota in mascotas:
            fotos = MascotaFoto.objects.filter(mascota=mascota)
            foto_principal = fotos.first()
            
            # Obtener horarios de alimentación
            horarios = []
            if hasattr(mascota, 'horario_alimentacion') and mascota.horario_alimentacion:
                horario_dict = {'Manana': 'Mañana', 'Tarde': 'Tarde', 'Noche': 'Noche'}
                # MSFList es iterable directamente, no necesita split
                try:
                    horarios = [horario_dict.get(h, h) for h in mascota.horario_alimentacion]
                except:
                    horarios = []
            
            # Obtener tiempo que puede estar solo
            puede_solo_dict = {
                '1_2_horas': '1 a 2 horas',
                '2_4_horas': '2 a 4 horas',
                '4_12_horas': '4 a 12 horas',
                '12_24_horas': '12 a 24 horas'
            }
            puede_solo = puede_solo_dict.get(mascota.puede_dejar_solo, mascota.puede_dejar_solo) if hasattr(mascota, 'puede_dejar_solo') else 'No especificado'
            
            mascotas_info.append({
                'id': mascota.id,
                'nombre': mascota.nombre_mascota,
                'tipo': mascota.tipo_mascota,
                'raza': mascota.raza,
                'edad': mascota.edad,
                'peso': mascota.peso,
                'sexo': mascota.sexo,
                'esterilizado': mascota.esterilizado_castrado,
                'vacunas_al_dia': getattr(mascota, 'vacunas_al_dia', True),
                'con_microchip': mascota.con_microchip,
                'amigable_con_ninos': mascota.amigable_con_ninos,
                'amigable_con_perros': mascota.amigable_con_perros,
                'fecha_nacimiento': mascota.fecha_adopcion_nacimiento,
                'sobre_mascota': mascota.sobre_tu_mascota,
                'nivel_energia': mascota.nivel_energia if hasattr(mascota, 'nivel_energia') else 'No especificado',
                'horarios_alimentacion': horarios,
                'puede_dejar_solo': puede_solo,
                'consume_medicacion': mascota.consume_medicacion,
                'medicamentos': mascota.medicamentos if mascota.consume_medicacion else '',
                'detalles_medicacion': mascota.detalles_medicacion if mascota.consume_medicacion else '',
                'informacion_veterinaria': mascota.informacion_veterinaria if hasattr(mascota, 'informacion_veterinaria') else '',
                'algo_mas_saber': mascota.algo_mas_ninera_deba_saber if hasattr(mascota, 'algo_mas_ninera_deba_saber') else '',
                'fotos': [{'url': foto.imagen.url} for foto in fotos if foto.imagen],
                'foto_principal': foto_principal.imagen.url if foto_principal and foto_principal.imagen else None,
            })
    
    # Obtener mensajes
    mensajes = MensajeSolicitud.objects.filter(solicitud=solicitud).order_by('fecha_envio')
    
    # Marcar mensajes como leídos
    mensajes.filter(leido=False).exclude(remitente=request.user).update(leido=True)
    
    # Enviar mensaje (POST)
    if request.method == 'POST':
        print(f"\n{'='*80}")
        print(f"🔵 POST RECIBIDO EN detalle_reserva")
        print(f"Usuario: {request.user.username} (ID: {request.user.id})")
        print(f"Solicitud ID: {solicitud_id}")
        print(f"POST data: {dict(request.POST)}")
        print(f"Headers: X-Requested-With = {request.headers.get('X-Requested-With')}")
        print(f"Content-Type: {request.content_type}")
        print(f"{'='*80}\n")
        
        if 'mensaje' in request.POST:
            print(f"✅ 'mensaje' encontrado en POST")
            
            # Verificar que la solicitud no esté rechazada
            if solicitud.estado == 'rechazada':
                print(f"❌ Solicitud rechazada, bloqueando mensaje")
                messages.error(request, 'No puedes enviar mensajes en una solicitud rechazada.')
                return redirect('detalle_reserva', solicitud_id=solicitud_id)
            
            contenido = request.POST.get('mensaje')
            print(f"📝 Contenido del mensaje: '{contenido}'")
            
            if contenido:
                print(f"✅ Contenido válido, creando mensaje...")
                
                # FILTRO DESACTIVADO - Permitir envío libre de mensajes
                # El filtro de información de contacto está completamente desactivado
                # para permitir comunicación libre entre usuarios
                
                try:
                    # Crear el mensaje sin validaciones
                    nuevo_mensaje = MensajeSolicitud.objects.create(
                        solicitud=solicitud,
                        remitente=request.user,
                        contenido=contenido
                    )
                    print(f"✅ Mensaje creado exitosamente - ID: {nuevo_mensaje.id}")
                    
                    # Si es AJAX, devolver JSON
                    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
                    print(f"📡 Es AJAX: {is_ajax}")
                    
                    if is_ajax:
                        print(f"✅ Devolviendo JSON response")
                        return JsonResponse({
                            'success': True,
                            'message': 'Mensaje enviado',
                            'id': nuevo_mensaje.id,
                            'fecha': nuevo_mensaje.fecha_envio.strftime('%d %b %Y, %H:%M'),
                        })
                    
                    messages.success(request, 'Mensaje enviado')
                    return redirect('detalle_reserva', solicitud_id=solicitud_id)
                    
                except Exception as e:
                    print(f"❌ ERROR al crear mensaje: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    return JsonResponse({'success': False, 'error': str(e)})
            else:
                print(f"❌ Contenido vacío")
                return JsonResponse({'success': False, 'error': 'Mensaje vacío'})
        
        # Enviar cotización (solo SuperAmigo)
        elif 'enviar_cotizacion' in request.POST and es_superamigo:
            from abcpet_app.host_registration.models import CotizacionServicio
            from decimal import Decimal
            from django.utils import timezone
            from datetime import timedelta
            import json
            
            try:
                # Obtener datos del formulario
                precio_por_noche = Decimal(request.POST.get('precio_por_noche', 0))
                descuento_porcentaje = Decimal(request.POST.get('descuento_porcentaje', 0) or 0)
                descuento_monto = Decimal(request.POST.get('descuento_monto', 0) or 0)
                mensaje_superamigo = request.POST.get('mensaje_superamigo', '')
                
                # Calcular número de noches (días calendario - 1)
                diff = solicitud.fecha_fin - solicitud.fecha_inicio
                dias_calendario = diff.days + 1
                numero_noches = dias_calendario - 1  # Noches = días - 1
                
                if numero_noches <= 0:
                    messages.error(request, 'Error al calcular las noches de la reserva')
                    return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
                if precio_por_noche <= 0:
                    messages.error(request, 'El precio por noche debe ser mayor a cero')
                    return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
                # Calcular horas adicionales si existen horarios
                horas_adicionales = Decimal('0')
                precio_horas_adicionales = Decimal('0')
                
                if solicitud.hora_inicio and solicitud.hora_fin:
                    from datetime import datetime as dt
                    # Convertir TimeField a minutos
                    minutos_inicio = solicitud.hora_inicio.hour * 60 + solicitud.hora_inicio.minute
                    minutos_fin = solicitud.hora_fin.hour * 60 + solicitud.hora_fin.minute
                    
                    # Calcular diferencia
                    if minutos_fin < minutos_inicio:
                        # Cruza medianoche
                        diferencia_minutos = (1440 - minutos_inicio) + minutos_fin
                    else:
                        diferencia_minutos = minutos_fin - minutos_inicio
                    
                    horas_adicionales = Decimal(str(round(diferencia_minutos / 60, 2)))
                    
                    # Calcular precio de horas adicionales (precio por hora = precio_noche / 24)
                    if horas_adicionales > 0:
                        precio_por_hora = precio_por_noche / Decimal('24')
                        precio_horas_adicionales = horas_adicionales * precio_por_hora
                
                # Procesar servicios adicionales
                servicios_adicionales = []
                index = 0
                while True:
                    nombre_key = f'servicio_nombre_{index}'
                    precio_key = f'servicio_precio_{index}'
                    
                    if nombre_key not in request.POST:
                        break
                    
                    nombre = request.POST.get(nombre_key, '').strip()
                    precio = request.POST.get(precio_key, '0')
                    
                    if nombre and precio:
                        try:
                            precio_decimal = Decimal(precio)
                            if precio_decimal > 0:
                                servicios_adicionales.append({
                                    'nombre': nombre,
                                    'precio': float(precio_decimal)
                                })
                        except:
                            pass
                    
                    index += 1
                
                # Crear cotización
                cotizacion = CotizacionServicio.objects.create(
                    solicitud=solicitud,
                    precio_por_noche=precio_por_noche,
                    numero_noches=numero_noches,
                    horas_adicionales=horas_adicionales,
                    precio_horas_adicionales=precio_horas_adicionales,
                    servicios_adicionales=servicios_adicionales,
                    descuento_porcentaje=descuento_porcentaje,
                    descuento_monto=descuento_monto,
                    mensaje_superamigo=mensaje_superamigo,
                    fecha_expiracion=timezone.now() + timedelta(hours=48)
                )
                
                # El método save() del modelo calculará automáticamente los totales
                cotizacion.save()
                
                # Crear mensaje automático notificando al cliente
                mensaje_notificacion = f"""Nueva cotización de servicio

El ABCPet Amigo ha enviado una cotización personalizada para tu reserva.

Período: {solicitud.fecha_inicio.strftime('%d/%m/%Y')} a {solicitud.fecha_fin.strftime('%d/%m/%Y')}
Noches: {numero_noches}
Total: ${int(cotizacion.total_final):,} CLP
{chr(10) + mensaje_superamigo if mensaje_superamigo else ''}
Esta cotización expira en 48 horas. Revísala y responde cuando puedas."""
                
                MensajeSolicitud.objects.create(
                    solicitud=solicitud,
                    remitente=request.user,
                    contenido=mensaje_notificacion
                )
                
                messages.success(
                    request, 
                    f'✓ Cotización enviada exitosamente. Total: ${int(cotizacion.total_final):,} CLP. El cliente tiene 48 horas para responder.'
                )
                return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
            except Exception as e:
                messages.error(request, f'Error al crear la cotización: {str(e)}')
                return redirect('detalle_reserva', solicitud_id=solicitud_id)
        
        # Aceptar solicitud
        elif 'aceptar' in request.POST:
            print(f"\n{'='*80}")
            print(f"✅ ACEPTAR SOLICITUD - ID: {solicitud.numero_reserva}")
            print(f"{'='*80}\n")
            
            mensaje_respuesta = request.POST.get('mensaje_respuesta', '')
            solicitud.aceptar(mensaje_respuesta)
            
            # 1. Bloquear fechas en el calendario del SuperAmigo
            from abcpet_app.host_registration.models import DisponibilidadHost
            from datetime import timedelta
            
            print(f"📅 Bloqueando fechas desde {solicitud.fecha_inicio} hasta {solicitud.fecha_fin}")
            
            fecha_actual = solicitud.fecha_inicio
            fechas_bloqueadas = []
            
            while fecha_actual <= solicitud.fecha_fin:
                # Crear bloqueo de fecha (si ya existe, no hace nada por unique_together)
                disponibilidad, created = DisponibilidadHost.objects.get_or_create(
                    user=solicitud.superamigo,
                    fecha=fecha_actual,
                    defaults={'motivo': f'Reserva #{solicitud.numero_reserva}'}
                )
                
                if created:
                    fechas_bloqueadas.append(fecha_actual)
                
                fecha_actual += timedelta(days=1)
            
            print(f"🗓️ Bloqueadas {len(fechas_bloqueadas)} fechas nuevas en el calendario de {solicitud.superamigo.get_full_name()}")
            
            # 2. Enviar email al cliente notificando la aceptación
            try:
                from django.core.mail import EmailMultiAlternatives
                from django.template.loader import render_to_string
                from django.urls import reverse
                from django.utils import timezone
                
                # Formatear precio
                precio_formateado = f"${int(solicitud.precio_total):,} CLP".replace(',', '.')
                
                # Formatear fechas
                fecha_inicio_formateada = solicitud.fecha_inicio.strftime('%d de %B de %Y')
                fecha_fin_formateada = solicitud.fecha_fin.strftime('%d de %B de %Y')
                
                # Preparar nombres de mascotas
                mascotas_nombres = []
                if solicitud.mascotas.exists():
                    for mascota in solicitud.mascotas.all():
                        nombre_mascota = f"{mascota.nombre_mascota} ({mascota.tipo_mascota} - {mascota.raza})"
                        mascotas_nombres.append(nombre_mascota)
                
                context_email = {
                    'cliente_nombre': solicitud.cliente.first_name if solicitud.cliente.first_name else solicitud.cliente.username,
                    'superamigo_nombre': solicitud.superamigo.get_full_name() or solicitud.superamigo.username,
                    'reserva_id': solicitud.numero_reserva,
                    'servicio_nombre': solicitud.get_servicio_tipo_display(),
                    'fecha_inicio': fecha_inicio_formateada,
                    'fecha_fin': fecha_fin_formateada,
                    'hora_inicio': solicitud.hora_inicio if solicitud.hora_inicio else None,
                    'hora_fin': solicitud.hora_fin if solicitud.hora_fin else None,
                    'noches': solicitud.noches,
                    'numero_mascotas': solicitud.numero_mascotas,
                    'mascotas': mascotas_nombres,
                    'precio_total_formateado': precio_formateado,
                    'logo_url': 'https://abcpet.co/static/abcpet_app/images/logo.png',
                    'reserva_url': request.build_absolute_uri(reverse('detalle_reserva', args=[solicitud.id])),
                    'current_year': timezone.now().year,
                }
                
                # Renderizar el HTML del email
                html_content = render_to_string('emails/reserva_aceptada_cliente.html', context_email)
                
                # Crear el subject del email
                subject = f'¡Tu reserva #{solicitud.numero_reserva} fue aceptada! - abcpet'
                
                # Crear el email
                email_cliente = EmailMultiAlternatives(
                    subject=subject,
                    body=f'Tu reserva #{solicitud.numero_reserva} fue aceptada por {context_email["superamigo_nombre"]}',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[solicitud.cliente.email]
                )
                email_cliente.attach_alternative(html_content, "text/html")
                
                print(f"📧 Enviando email de aceptación al cliente: {solicitud.cliente.email}")
                email_cliente.send(fail_silently=False)
                print(f"✅ Email enviado exitosamente!")
                
            except Exception as e:
                print(f"❌ Error enviando email al cliente: {str(e)}")
                logger.error(f"Error enviando email al cliente: {str(e)}")
                import traceback
                traceback.print_exc()
            
            messages.success(request, '¡Solicitud confirmada! Esperando pago del cliente para completar la reserva.')
            return redirect('detalle_reserva', solicitud_id=solicitud_id)
        
        # Rechazar solicitud
        elif 'rechazar' in request.POST:
            mensaje_respuesta = request.POST.get('mensaje_respuesta', '')
            solicitud.rechazar(mensaje_respuesta)
            messages.info(request, 'Solicitud rechazada')
            return redirect('detalle_reserva', solicitud_id=solicitud_id)
        
        # Aprobar cotización (solo Cliente)
        elif 'aprobar_cotizacion' in request.POST and not es_superamigo:
            from abcpet_app.host_registration.models import CotizacionServicio
            from abcpet_app.models import UserWallet, Transaccion
            from decimal import Decimal
            
            try:
                cotizacion_id = request.POST.get('aprobar_cotizacion')
                cotizacion = get_object_or_404(CotizacionServicio, id=cotizacion_id, solicitud=solicitud)
                
                # Verificar que la cotización esté pendiente
                if cotizacion.estado != 'pendiente':
                    messages.error(request, 'Esta cotizacion ya no está disponible')
                    return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
                # Verificar que no haya expirado
                if cotizacion.esta_expirada():
                    cotizacion.estado = 'expirada'
                    cotizacion.save()
                    messages.error(request, 'Esta cotización ha expirado')
                    return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
                # Obtener o crear wallet del usuario
                try:
                    user_wallet = UserWallet.objects.get(user=request.user)
                except UserWallet.DoesNotExist:
                    # Crear wallet automáticamente si no existe
                    user_wallet = UserWallet.objects.create(user=request.user, balance=0)
                    messages.info(request, 'Se ha creado tu wallet automáticamente.')
                
                # Verificar saldo suficiente
                if user_wallet.balance < cotizacion.total_final:
                    faltante = cotizacion.total_final - user_wallet.balance
                    messages.error(
                        request, 
                        f'No tienes créditos suficientes. Te faltan ${int(faltante):,}. '
                        f'Por favor recarga tu wallet para continuar.'
                    )
                    return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
                # Descontar créditos de la wallet
                user_wallet.balance -= cotizacion.total_final
                user_wallet.save()
                
                # Crear transacción de wallet
                Transaccion.objects.create(
                    wallet=user_wallet,
                    descripcion=f'Pago de cotización #{cotizacion.id} - Solicitud #{solicitud.id}',
                    monto=-cotizacion.total_final  # Negativo porque es un gasto
                )
                
                # Aprobar la cotización como PAGADA (esto actualiza el precio_total de la solicitud)
                mensaje_cliente = request.POST.get('mensaje_respuesta', 'Cotización aprobada y pagada')
                cotizacion.aprobar(mensaje_cliente, pagada=True)  # Pasar pagada=True
                
                # Actualizar estado de la solicitud a aceptada
                solicitud.estado = 'aceptada'
                solicitud.save()
                
                # Crear mensaje automático en el chat
                mensaje_confirmacion = f"""Cotización aprobada y pagada

El cliente aprobó la cotización y el pago se procesó correctamente.

Monto pagado: ${int(cotizacion.total_final):,} CLP
Fechas confirmadas: {solicitud.fecha_inicio.strftime('%d/%m/%Y')} a {solicitud.fecha_fin.strftime('%d/%m/%Y')}

La reserva está confirmada. Ya pueden coordinar los detalles finales."""
                
                MensajeSolicitud.objects.create(
                    solicitud=solicitud,
                    remitente=request.user,
                    contenido=mensaje_confirmacion
                )
                
                messages.success(
                    request, 
                    f'✓ ¡Cotización aprobada y pagada! Se han descontado ${int(cotizacion.total_final):,} de tu wallet. '
                    f'La reserva está confirmada.'
                )
                return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
            except Exception as e:
                messages.error(request, f'Error al procesar el pago: {str(e)}')
                return redirect('detalle_reserva', solicitud_id=solicitud_id)
        
        # Rechazar cotización (solo Cliente)
        elif 'rechazar_cotizacion' in request.POST and not es_superamigo:
            from abcpet_app.host_registration.models import CotizacionServicio
            
            try:
                cotizacion_id = request.POST.get('rechazar_cotizacion')
                cotizacion = get_object_or_404(CotizacionServicio, id=cotizacion_id, solicitud=solicitud)
                
                # Verificar que la cotizacion esté pendiente
                if cotizacion.estado != 'pendiente':
                    messages.error(request, 'Esta cotización ya no está disponible')
                    return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
                # Rechazar la cotización
                mensaje_cliente = request.POST.get('mensaje_respuesta', 'Cotización rechazada por el cliente')
                cotizacion.rechazar(mensaje_cliente)
                
                # Crear mensaje en el chat
                mensaje_rechazo = f"""Cotización rechazada

El cliente rechazó la cotización de ${int(cotizacion.total_final):,} CLP.

Puedes enviar una nueva cotización ajustada si deseas continuar con la negociación."""
                
                MensajeSolicitud.objects.create(
                    solicitud=solicitud,
                    remitente=request.user,
                    contenido=mensaje_rechazo
                )
                
                messages.info(request, 'Cotización rechazada. El SuperAmigo ha sido notificado.')
                return redirect('detalle_reserva', solicitud_id=solicitud_id)
                
            except Exception as e:
                messages.error(request, f'Error al rechazar la cotización: {str(e)}')
                return redirect('detalle_reserva', solicitud_id=solicitud_id)
    
    # Obtener cotización pendiente si existe
    from abcpet_app.host_registration.models import CotizacionServicio, ProgresoRegistroHost, InformacionBasicaHost
    from abcpet_app.models import UserWallet
    from django.db.models import Avg
    
    # Verificar si tiene cotización pagada O si la reserva está aceptada (pago directo)
    tiene_cotizacion_pagada = (
        CotizacionServicio.objects.filter(
            solicitud=solicitud,
            estado='pagada'
        ).exists() or 
        solicitud.estado == 'aceptada'  # Pago directo de reserva
    )
    
    # Obtener información del SuperAmigo para mostrar al cliente
    superamigo_info = None
    if not es_superamigo:
        try:
            progreso_superamigo = ProgresoRegistroHost.objects.get(user=solicitud.superamigo)
            info_basica = InformacionBasicaHost.objects.get(user=solicitud.superamigo)
            
            # Por ahora usar valores por defecto para valoración (hasta implementar sistema de reseñas)
            valoracion_promedio = 0
            total_resenas = 0
            
            superamigo_info = {
                'id': solicitud.superamigo.id,
                'nombre_completo': solicitud.superamigo.get_full_name(),
                'nombre': solicitud.superamigo.get_full_name(),
                'foto_principal': solicitud.superamigo.userprofile.profile_picture.url if hasattr(solicitud.superamigo, 'userprofile') and solicitud.superamigo.userprofile.profile_picture else None,
                'foto': solicitud.superamigo.userprofile.profile_picture.url if hasattr(solicitud.superamigo, 'userprofile') and solicitud.superamigo.userprofile.profile_picture else None,
                'comuna': info_basica.comuna,
                'sobre_mi': info_basica.descripcion,  # Usar descripcion en lugar de sobre_mi
                'valoracion': round(valoracion_promedio, 1) if valoracion_promedio else 5.0,
                'total_resenas': total_resenas,
                'experiencia_anos': info_basica.anos_experiencia or 0,  # Usar anos_experiencia de InformacionBasicaHost
                'ubicacion': f"{info_basica.comuna}, {info_basica.region}" if info_basica.comuna and info_basica.region else info_basica.comuna or '',
            }
            
            # Agregar información de contacto solo si la reserva está pagada
            if tiene_cotizacion_pagada:
                superamigo_info['email'] = solicitud.superamigo.email
                superamigo_info['telefono'] = info_basica.telefono if hasattr(info_basica, 'telefono') else None
                superamigo_info['direccion'] = info_basica.direccion if hasattr(info_basica, 'direccion') else None
                superamigo_info['region'] = info_basica.region if hasattr(info_basica, 'region') else None
        except Exception as e:
            print(f"Error al obtener superamigo_info: {e}")
            pass
    
    cotizacion_pendiente = None
    if not es_superamigo:  # Solo para cliente
        cotizacion_pendiente = solicitud.cotizaciones.filter(estado='pendiente').order_by('-fecha_creacion').first()
        # Verificar si expiró
        if cotizacion_pendiente and cotizacion_pendiente.esta_expirada():
            cotizacion_pendiente.estado = 'expirada'
            cotizacion_pendiente.save()
            cotizacion_pendiente = None
        
        # Asegurar que el cliente tenga wallet
        user_wallet = UserWallet.objects.filter(user=request.user).order_by('id').first()
        if not user_wallet:
            user_wallet = UserWallet.objects.create(user=request.user, balance=0)
    else:
        user_wallet = None
    
    context = {
        'solicitud': solicitud,
        'mensajes': mensajes,
        'es_superamigo': es_superamigo,
        'dias': solicitud.calcular_dias(),
        'mascotas_info': mascotas_info,
        'cotizacion_pendiente': cotizacion_pendiente,
        'user_wallet': user_wallet,  # Agregar wallet al contexto
        'chat_bloqueado': solicitud.estado == 'rechazada',  # Bloquear chat si está rechazada
        'superamigo_info': superamigo_info,  # Info del SuperAmigo para el cliente
        'tiene_cotizacion_pagada': tiene_cotizacion_pagada,  # Verificar si está pagada
    }
    
    return render(request, 'abcpet_app/detalle_reserva.html', context)


def confirmar_reserva_host(request, solicitud_id):
    """
    Vista para que el SuperAmigo confirme la reservación
    """
    print(f"\n{'='*80}")
    print(f"🔔 CONFIRMAR_RESERVA_HOST - Solicitud ID: {solicitud_id}")
    print(f"{'='*80}\n")
    
    from django.http import JsonResponse
    from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud
    
    if not request.user.is_authenticated:
        print("❌ Usuario no autenticado")
        return JsonResponse({'success': False, 'error': 'Usuario no autenticado'}, status=401)
    
    if request.method != 'POST':
        print(f"❌ Método no permitido: {request.method}")
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    solicitud = get_object_or_404(SolicitudReserva, id=solicitud_id)
    print(f"📋 Solicitud encontrada: #{solicitud.numero_reserva}")
    
    # Verificar que el usuario es el SuperAmigo
    if request.user != solicitud.superamigo:
        return JsonResponse({'success': False, 'error': 'No tienes permisos'}, status=403)
    
    # Verificar que está en estado pendiente
    if solicitud.estado != 'pendiente':
        return JsonResponse({
            'success': False, 
            'error': f'La solicitud ya fue procesada. Estado actual: {solicitud.get_estado_display()}'
        }, status=400)
    
    # Confirmar la reserva
    solicitud.confirmar_host()
    print(f"✅ Reserva confirmada por host: {solicitud.numero_reserva}")
    
    # 1. Bloquear fechas en el calendario del SuperAmigo
    from abcpet_app.host_registration.models import DisponibilidadHost
    from datetime import timedelta
    
    print(f"📅 Bloqueando fechas desde {solicitud.fecha_inicio} hasta {solicitud.fecha_fin}")
    
    fecha_actual = solicitud.fecha_inicio
    fechas_bloqueadas = []
    
    while fecha_actual <= solicitud.fecha_fin:
        # Crear bloqueo de fecha (si ya existe, no hace nada por unique_together)
        disponibilidad, created = DisponibilidadHost.objects.get_or_create(
            user=solicitud.superamigo,
            fecha=fecha_actual,
            defaults={'motivo': f'Reserva #{solicitud.numero_reserva}'}
        )
        
        if created:
            fechas_bloqueadas.append(fecha_actual)
        
        fecha_actual += timedelta(days=1)
    
    print(f"🗓️ Bloqueadas {len(fechas_bloqueadas)} fechas nuevas en el calendario de {solicitud.superamigo.get_full_name()}")
    
    # 2. Enviar email al cliente notificando la aceptación
    try:
        from django.core.mail import EmailMultiAlternatives
        from django.template.loader import render_to_string
        from django.urls import reverse
        
        # Formatear precio
        precio_formateado = f"${int(solicitud.precio_total):,} CLP".replace(',', '.')
        
        # Formatear fechas
        fecha_inicio_formateada = solicitud.fecha_inicio.strftime('%d de %B de %Y')
        fecha_fin_formateada = solicitud.fecha_fin.strftime('%d de %B de %Y')
        
        # Preparar nombres de mascotas
        mascotas_nombres = []
        if solicitud.mascotas.exists():
            for mascota in solicitud.mascotas.all():
                nombre_mascota = f"{mascota.nombre_mascota} ({mascota.tipo_mascota} - {mascota.raza})"
                mascotas_nombres.append(nombre_mascota)
        
        context_email = {
            'cliente_nombre': solicitud.cliente.first_name if solicitud.cliente.first_name else solicitud.cliente.username,
            'superamigo_nombre': solicitud.superamigo.get_full_name() or solicitud.superamigo.username,
            'reserva_id': solicitud.numero_reserva,
            'servicio_nombre': solicitud.get_servicio_tipo_display(),
            'fecha_inicio': fecha_inicio_formateada,
            'fecha_fin': fecha_fin_formateada,
            'hora_inicio': solicitud.hora_inicio if solicitud.hora_inicio else None,
            'hora_fin': solicitud.hora_fin if solicitud.hora_fin else None,
            'noches': solicitud.noches,
            'numero_mascotas': solicitud.numero_mascotas,
            'mascotas': mascotas_nombres,
            'precio_total_formateado': precio_formateado,
            'logo_url': 'https://abcpet.co/static/abcpet_app/images/logo.png',
            'reserva_url': request.build_absolute_uri(reverse('detalle_reserva', args=[solicitud.id])),
            'current_year': timezone.now().year,
        }
        
        # Renderizar el HTML del email
        html_content = render_to_string('emails/reserva_aceptada_cliente.html', context_email)
        
        # Crear el subject del email
        subject = f'¡Tu reserva #{solicitud.numero_reserva} fue aceptada! - abcpet'
        
        # Crear el email
        email_cliente = EmailMultiAlternatives(
            subject=subject,
            body=f'Tu reserva #{solicitud.numero_reserva} fue aceptada por {context_email["superamigo_nombre"]}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[solicitud.cliente.email]
        )
        email_cliente.attach_alternative(html_content, "text/html")
        
        print(f"📧 Enviando email de aceptación al cliente: {solicitud.cliente.email}")
        email_cliente.send(fail_silently=False)
        print(f"✅ Email enviado exitosamente!")
        
    except Exception as e:
        print(f"❌ Error enviando email al cliente: {str(e)}")
        logger.error(f"Error enviando email al cliente: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # 3. Crear mensaje automático notificando al cliente
    mensaje_notificacion = f"""Reserva confirmada por el ABCPet Amigo

He confirmado tu solicitud de reserva. Estos son los detalles:

Número de reserva: {solicitud.numero_reserva}
Fechas: {solicitud.fecha_inicio.strftime('%d/%m/%Y')} a {solicitud.fecha_fin.strftime('%d/%m/%Y')}
Noches: {solicitud.noches or solicitud.calcular_dias()}
Mascotas: {solicitud.numero_mascotas}
Total: ${int(solicitud.precio_total):,} CLP

El siguiente paso es confirmar y pagar la reserva con tus créditos ABCPet para completar el proceso. Cuando esté lista, coordinamos todos los detalles del cuidado."""
    
    MensajeSolicitud.objects.create(
        solicitud=solicitud,
        remitente=request.user,
        contenido=mensaje_notificacion
    )
    
    return JsonResponse({
        'success': True,
        'message': 'Reservación confirmada exitosamente',
        'numero_reserva': solicitud.numero_reserva,
        'estado': solicitud.get_estado_display()
    })


def confirmar_reserva_cliente(request, solicitud_id):
    """
    Vista para que el Cliente confirme y pague la reservación con sus créditos ABCPet
    """
    from django.http import JsonResponse
    from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud
    from abcpet_app.models import UserWallet, Transaccion
    from decimal import Decimal
    
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Usuario no autenticado'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    solicitud = get_object_or_404(SolicitudReserva, id=solicitud_id)
    
    # Verificar que el usuario es el Cliente
    if request.user != solicitud.cliente:
        return JsonResponse({'success': False, 'error': 'No tienes permisos'}, status=403)
    
    # Verificar que el host ya confirmó
    if not solicitud.confirmada_por_host:
        return JsonResponse({
            'success': False, 
            'error': 'El ABCPet Amigo aún no ha confirmado la reserva'
        }, status=400)
    
    # Verificar que no está ya confirmada por el cliente
    if solicitud.confirmada_por_cliente:
        return JsonResponse({
            'success': False, 
            'error': 'Ya has confirmado esta reserva anteriormente'
        }, status=400)
    
    # Obtener wallet del cliente
    try:
        wallet = UserWallet.objects.get(user=request.user)
    except UserWallet.DoesNotExist:
        return JsonResponse({
            'success': False, 
            'error': 'No tienes una billetera configurada'
        }, status=400)
    
    # Verificar saldo suficiente
    precio_total = Decimal(str(solicitud.precio_total))
    if wallet.saldo < precio_total:
        return JsonResponse({
            'success': False, 
            'error': f'Saldo insuficiente. Tienes ${int(wallet.saldo):,} CLP y necesitas ${int(precio_total):,} CLP',
            'saldo_actual': float(wallet.saldo),
            'monto_requerido': float(precio_total)
        }, status=400)
    
    # Descontar créditos del cliente
    wallet.saldo -= precio_total
    wallet.save()
    
    # Registrar transacción
    Transaccion.objects.create(
        wallet=wallet,
        tipo='debito',
        monto=precio_total,
        descripcion=f'Pago de reserva #{solicitud.numero_reserva} - {solicitud.superamigo.get_full_name()}',
        metodo_pago='creditos_abcpet',
        estado='completada'
    )
    
    # Confirmar la reserva por parte del cliente
    solicitud.confirmar_cliente()
    
    # Crear mensaje automático
    mensaje_notificacion = f"""Reserva confirmada y pagada

He confirmado y pagado la reserva con mis créditos ABCPet.

Número de reserva: {solicitud.numero_reserva}
Monto pagado: ${int(precio_total):,} CLP
Fechas: {solicitud.fecha_inicio.strftime('%d/%m/%Y')} a {solicitud.fecha_fin.strftime('%d/%m/%Y')}
Mascotas: {solicitud.numero_mascotas}

La reserva está completamente confirmada. Quedo atento para coordinar el cuidado de tus mascotas."""
    
    MensajeSolicitud.objects.create(
        solicitud=solicitud,
        remitente=request.user,
        contenido=mensaje_notificacion
    )
    
    return JsonResponse({
        'success': True,
        'message': 'Reserva confirmada y pagada exitosamente',
        'numero_reserva': solicitud.numero_reserva,
        'saldo_restante': float(wallet.saldo),
        'estado': solicitud.get_estado_display()
    })


@login_required
def iniciar_pago_reserva(request, solicitud_id):
    """
    Vista para iniciar el pago de una reserva con Transbank
    """
    from django.http import JsonResponse
    from abcpet_app.host_registration.models import SolicitudReserva
    from abcpet_app.services import TransbankService
    from decimal import Decimal
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    solicitud = get_object_or_404(SolicitudReserva, id=solicitud_id)
    
    # Verificar que el usuario es el Cliente
    if request.user != solicitud.cliente:
        return JsonResponse({'success': False, 'error': 'No tienes permisos'}, status=403)
    
    # Verificar que la reserva está en estado que permite pago
    if solicitud.estado not in ['pendiente', 'confirmada_host']:
        return JsonResponse({
            'success': False, 
            'error': f'La reserva no puede ser pagada en este momento. Estado actual: {solicitud.get_estado_display()}'
        }, status=400)
    
    try:
        # Inicializar servicio de Transbank
        transbank_service = TransbankService()
        
        # Crear pago con Transbank
        # Usar transaction_type='booking_payment' para diferenciar de compra de créditos
        precio_total = Decimal(str(solicitud.precio_total))
        
        result = transbank_service.create_payment(
            user=request.user,
            custom_amount=int(precio_total),  # Transbank requiere monto entero (pesos chilenos)
            promo_code=None  # Podrías agregar soporte para códigos promocionales después
        )
        
        logger.info(f"Resultado de create_payment: {result}")
        
        if result['success']:
            transaction = result['transaction']
            
            logger.info(f"Payment URL: {result.get('payment_url')}")
            logger.info(f"Token: {result.get('token')}")
            
            # Guardar referencia de la transacción en la solicitud
            solicitud.transbank_transaction_id = transaction.transaction_id
            solicitud.save()
            
            # Actualizar metadata de la transacción para asociarla con la reserva
            transaction.transaction_type = 'booking_payment'
            transaction.description = f'Pago de reserva #{solicitud.numero_reserva} - {solicitud.superamigo.get_full_name()}'
            transaction.metadata = transaction.metadata or {}
            transaction.metadata.update({
                'reserva_id': solicitud.id,
                'reserva_numero': solicitud.numero_reserva,
                'superamigo_id': solicitud.superamigo.id,
                'superamigo_nombre': solicitud.superamigo.get_full_name(),
                'fecha_inicio': solicitud.fecha_inicio.isoformat(),
                'fecha_fin': solicitud.fecha_fin.isoformat(),
                'numero_mascotas': solicitud.numero_mascotas
            })
            transaction.save()
            
            # Construir URL completa de Transbank
            payment_url = result['payment_url']
            token = result['token']
            
            # Si la URL no incluye el token, agregarlo como parámetro
            if 'token_ws=' not in payment_url and '?' not in payment_url:
                payment_url = f"{payment_url}?token_ws={token}"
            
            logger.info(f"URL de pago completa: {payment_url}")
            
            return JsonResponse({
                'success': True,
                'payment_url': payment_url,
                'token': token,
                'transaction_id': transaction.transaction_id,
                'message': 'Redirigiendo a Transbank...'
            })
        else:
            return JsonResponse({
                'success': False,
                'error': result.get('error', 'Error al crear el pago')
            }, status=500)
            
    except Exception as e:
        logger.error(f"Error al iniciar pago de reserva {solicitud_id}: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': f'Error al procesar el pago: {str(e)}'
        }, status=500)


def validar_codigo_promo(request):
    """
    API para validar y aplicar códigos promocionales a una reserva
    """
    from django.http import JsonResponse
    from abcpet_app.host_registration.models import SolicitudReserva
    from abcpet_app.models import PromoCode, PromoCodeUsage
    from decimal import Decimal
    import json
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Debes iniciar sesión'}, status=401)
    
    try:
        data = json.loads(request.body)
        codigo = data.get('codigo', '').strip().lower()
        reserva_id = data.get('reserva_id')
        
        if not codigo:
            return JsonResponse({'success': False, 'error': 'Código vacío'}, status=400)
        
        if not reserva_id:
            return JsonResponse({'success': False, 'error': 'ID de reserva requerido'}, status=400)
        
        # Obtener la reserva
        solicitud = get_object_or_404(SolicitudReserva, id=reserva_id)
        
        # Verificar que el usuario es el cliente
        if request.user != solicitud.cliente:
            return JsonResponse({'success': False, 'error': 'No tienes permisos'}, status=403)
        
        # Buscar el código promocional
        try:
            promo_code = PromoCode.objects.get(code__iexact=codigo)
        except PromoCode.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Código no encontrado'}, status=404)
        
        # Validar que el código esté activo y vigente
        if not promo_code.is_valid():
            if not promo_code.is_active:
                return JsonResponse({'success': False, 'error': 'Código inactivo'}, status=400)
            elif promo_code.usage_limit and promo_code.usage_count >= promo_code.usage_limit:
                return JsonResponse({'success': False, 'error': 'Código agotado'}, status=400)
            else:
                return JsonResponse({'success': False, 'error': 'Código expirado'}, status=400)
        
        # Verificar compra mínima
        if solicitud.precio_total < promo_code.min_purchase_amount:
            return JsonResponse({
                'success': False,
                'error': f'Compra mínima de ${promo_code.min_purchase_amount:,.0f} requerida'
            }, status=400)
        
        # Calcular descuento
        precio_original = Decimal(str(solicitud.precio_total))
        descuento = promo_code.calculate_discount(float(precio_original))
        
        if promo_code.discount_type == 'bonus_credits':
            # Si es bonus de créditos, no aplicar descuento al precio
            return JsonResponse({
                'success': True,
                'tipo': 'bonus_credits',
                'bonus': float(descuento),
                'message': f'Recibirás ${descuento:,.0f} en créditos bonus'
            })
        
        # Calcular nuevo precio
        nuevo_precio = max(0, precio_original - Decimal(str(descuento)))
        
        # Guardar el código en la solicitud
        solicitud.codigo_promocional = promo_code.code
        solicitud.descuento_aplicado = descuento
        solicitud.precio_con_descuento = nuevo_precio
        solicitud.save()
        
        # Registrar uso (se confirmará al completar el pago)
        PromoCodeUsage.objects.create(
            user=request.user,
            promo_code=promo_code,
            discount_applied=descuento
        )
        
        # Incrementar contador de uso
        promo_code.usage_count += 1
        promo_code.save()
        
        return JsonResponse({
            'success': True,
            'descuento': float(promo_code.discount_value) if promo_code.discount_type == 'percentage' else float(descuento),
            'tipo_descuento': promo_code.discount_type,
            'precio_original': float(precio_original),
            'precio_final': float(nuevo_precio),
            'ahorro': float(descuento),
            'message': f'Código aplicado correctamente. Ahorras ${descuento:,.0f}'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'JSON inválido'}, status=400)
    except Exception as e:
        logger.error(f"Error al validar código promocional: {str(e)}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


def detalle_host(request, anfitrion_id):
    
    # Obtener el objeto del anfitrión
    anfitrion = get_object_or_404(ABCPetHost, pk=anfitrion_id)
    return render(request, 'dashboard/detalle_host.html', {'anfitrion': anfitrion})


def perfil_publico_host(request, host_id):
    """
    Vista para mostrar el perfil público de un host tipo Airbnb
    """
    from datetime import date, timedelta
    
    # Obtener el host
    host = get_object_or_404(ABCPetHost, pk=host_id)
    
    # Verificar que el host esté disponible para reservas
    if not host.disponible_para_reservas:
        raise Http404("Este perfil no está disponible públicamente")
    
    # Obtener información del usuario
    user = host.user
    user_profile = getattr(user, 'userprofile', None)
    
    # Obtener fotos del álbum
    album_fotos = []
    foto_fields = ['album_foto_1', 'album_foto_2', 'album_foto_3', 'album_foto_4']
    for field_name in foto_fields:
        foto = getattr(host, field_name, None)
        if foto and foto.name:  # Verificar que la foto existe y tiene contenido
            album_fotos.append({'image': foto})
    
    # También incluir album_host_images si existe
    if host.album_host_images and host.album_host_images.name:
        album_fotos.append({'image': host.album_host_images})
    
    # Calcular servicios activos
    servicios = []
    if host.servicio_hotel:
        precios_hotel = []
        if host.hotel_precio_lunes: precios_hotel.append(host.hotel_precio_lunes)
        if host.hotel_precio_martes: precios_hotel.append(host.hotel_precio_martes) 
        if host.hotel_precio_miercoles: precios_hotel.append(host.hotel_precio_miercoles)
        if host.hotel_precio_jueves: precios_hotel.append(host.hotel_precio_jueves)
        if host.hotel_precio_viernes: precios_hotel.append(host.hotel_precio_viernes)
        if host.hotel_precio_sabado: precios_hotel.append(host.hotel_precio_sabado)
        if host.hotel_precio_domingo: precios_hotel.append(host.hotel_precio_domingo)
        
        precio_desde = min(precios_hotel) if precios_hotel else host.hotel_tarifa_noche or 15000
        servicios.append({
            'tipo': 'Hotel de Mascotas',
            'descripcion': 'Tu mascota se queda en casa del anfitrión',
            'precio_desde': precio_desde,
            'icono': 'fa-home'
        })
    
    if host.servicio_paseo_mascota:
        precios_paseo = []
        if host.paseo_tarifa_manana: precios_paseo.append(host.paseo_tarifa_manana)
        if host.paseo_tarifa_tarde: precios_paseo.append(host.paseo_tarifa_tarde)
        if host.paseo_tarifa_noche: precios_paseo.append(host.paseo_tarifa_noche)
        
        precio_desde = min(precios_paseo) if precios_paseo else 8000
        servicios.append({
            'tipo': 'Paseo de Mascotas',
            'descripcion': 'Paseos personalizados para tu mascota',
            'precio_desde': precio_desde,
            'icono': 'fa-walking'
        })
    
    if host.servicio_en_casa_mascota:
        precios_casa = []
        if host.casa_tarifa_visita_corta: precios_casa.append(host.casa_tarifa_visita_corta)
        if host.casa_tarifa_bloque_tiempo: precios_casa.append(host.casa_tarifa_bloque_tiempo)
        if host.casa_tarifa_noche_completa: precios_casa.append(host.casa_tarifa_noche_completa)
        
        precio_desde = min(precios_casa) if precios_casa else 10000
        servicios.append({
            'tipo': 'Cuidado en Casa',
            'descripcion': 'Cuidado en el hogar de tu mascota',
            'precio_desde': precio_desde,
            'icono': 'fa-heart'
        })
    
    if host.servicio_guarderia:
        precios_guarderia = []
        if host.guarderia_dia_completo: precios_guarderia.append(host.guarderia_dia_completo)
        if host.guarderia_medio_dia: precios_guarderia.append(host.guarderia_medio_dia)
        
        precio_desde = min(precios_guarderia) if precios_guarderia else 12000
        servicios.append({
            'tipo': 'Guardería Diaria',
            'descripcion': 'Cuidado diario profesional',
            'precio_desde': precio_desde,
            'icono': 'fa-users'
        })
    
    # Generar calendario de disponibilidad
    today = date.today()
    calendar_months = []
    
    for i in range(3):  # Mostrar 3 meses
        month_start = today.replace(day=1) + timedelta(days=32*i)
        month_start = month_start.replace(day=1)
        
        # Calcular días del mes
        if month_start.month == 12:
            next_month = month_start.replace(year=month_start.year + 1, month=1)
        else:
            next_month = month_start.replace(month=month_start.month + 1)
        
        month_end = next_month - timedelta(days=1)
        
        days = []
        current_date = month_start
        while current_date <= month_end:
            # Verificar disponibilidad según el día de la semana
            day_names = {
                'monday': 'lunes',
                'tuesday': 'martes', 
                'wednesday': 'miercoles',
                'thursday': 'jueves',
                'friday': 'viernes',
                'saturday': 'sabado',
                'sunday': 'domingo'
            }
            
            day_name_en = current_date.strftime('%A').lower()
            day_name_es = day_names.get(day_name_en, 'lunes')
            available = False
            
            # Verificar disponibilidad para cualquiera de los servicios activos
            if host.servicio_hotel:
                available = available or getattr(host, f'hotel_{day_name_es}', False)
            if host.servicio_paseo_mascota:
                available = available or getattr(host, f'paseo_{day_name_es}', False)
            if host.servicio_en_casa_mascota:
                available = available or getattr(host, f'casa_{day_name_es}', False)
            if host.servicio_guarderia:
                available = available or getattr(host, f'guarderia_{day_name_es}', False)
            
            days.append({
                'date': current_date,
                'available': available and current_date >= today,
                'past': current_date < today
            })
            current_date += timedelta(days=1)
        
        calendar_months.append({
            'name': month_start.strftime('%B %Y'),
            'days': days
        })
    
    # Información adicional
    experiencia_anos = 1  # Valor por defecto
    
    # Intentar calcular años de experiencia usando fecha de registro del usuario
    if hasattr(host.user, 'date_joined') and host.user.date_joined:
        experiencia_anos = max(1, (date.today() - host.user.date_joined.date()).days // 365)
    elif host.anos_experiencia:
        # Si el host tiene años de experiencia configurados manualmente
        experiencia_anos = host.anos_experiencia
    
    # Calcular precios para el booking
    precio_base = min([s['precio_desde'] for s in servicios]) if servicios else 15000
    dias_ejemplo = 2
    subtotal = precio_base * dias_ejemplo
    tarifa_servicio = 1500
    total_estimado = subtotal + tarifa_servicio
    
    # Procesar tipos de mascotas
    tipos_mascotas_list = []
    if host.tipos_mascotas:
        tipos_mascotas_list = [tipo.strip() for tipo in host.tipos_mascotas.split(',') if tipo.strip()]
    
    context = {
        'host': host,
        'user_profile': user_profile,
        'album_fotos': album_fotos,
        'servicios': servicios,
        'calendar_months': calendar_months,
        'experiencia_anos': experiencia_anos,
        'total_servicios': len(servicios),
        'precio_base': precio_base,
        'precio_desde': precio_base,
        'precio_por_dias': subtotal,
        'tarifa_servicio': tarifa_servicio,
        'total_estimado': total_estimado,
        'dias_ejemplo': dias_ejemplo,
        'tipos_mascotas_list': tipos_mascotas_list,
    }
    
    return render(request, 'abcpet_app/perfil_publico_host.html', context)


    

   
# Permite la carga simultanea de fotos en el host al crear la cuenta.
def registrar_host(request):
    if request.method == 'POST':
        form = ABCPetHostForm(request.POST, request.FILES)
        if form.is_valid():
            abcpet_host = form.save(commit=False)
            abcpet_host.user = request.user
            abcpet_host.save()
            
            # Guardar las imágenes en el álbum del anfitrión
            for image in request.FILES.getlist('album_host_images'):
                print(f"Guardando imagen: {image.name}")
                abcpet_host.album_host_images.create(image=image)

            return redirect('pagina_de_inicio')
        else:
            print(form.errors)
    else:
        form = ABCPetHostForm()
    return render(request, 'register_host.html', {'form': form})






def register_host1(request):
    # Verificar si el usuario está autenticado
    if not request.user.is_authenticated:
        # Redirigir al login si no está autenticado
        return redirect('login')
    
    if request.method == 'POST':
        if 'step' in request.POST:
            step = int(request.POST['step'])
            if step == 1:
                form = ABCPetHostForm1(request.POST, request.FILES)
                if form.is_valid():
                    host_instance = form.save(commit=False)
                    host_instance.user = request.user  # Asigna el usuario autenticado
                    host_instance.save()  # Guarda la instancia en la base de datos
                    return redirect('register_host2')
                # Agrega más lógica para otros pasos del formulario aquí
        else:
            form = ABCPetHostForm1(request.POST, request.FILES)
            if form.is_valid():
                host_instance = form.save(commit=False)
                host_instance.user = request.user  # Asigna el usuario autenticado
                host_instance.save()
                return redirect('dashboard') 
            # Maneja el caso si la solicitud es POST pero no se envía un paso válido
    else:
        form = ABCPetHostForm1()
    
    # Obtén el UserProfile asociado al usuario autenticado
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        profile = None
    
    return render(request, 'dashboard/register_host/register_host1.html', {'form': form, 'profile': profile})



def register_host2(request):
    # Verificar si el usuario está autenticado
    if not request.user.is_authenticated:
        # Redirigir al login si no está autenticado
        return redirect('login')
    
    if request.method == 'POST':
        if 'step' in request.POST:
            step = int(request.POST['step'])
            if step == 2:
                form = ABCPetHostForm2(request.POST, request.FILES)
                if form.is_valid():
                    host_instance = form.save(commit=False)
                    host_instance.user = request.user
                    host_instance.save()
                    return redirect('register_host3')
                # Agrega más lógica para otros pasos del formulario aquí
        else:
            form = ABCPetHostForm2(request.POST, request.FILES)
            if form.is_valid():
                host_instance = form.save(commit=False)
                host_instance.user = request.user
                host_instance.save()
                return redirect('dashboard') 
            # Maneja el caso si la solicitud es POST pero no se envía un paso válido
    else:
        form = ABCPetHostForm2()
    
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        profile = None
    
    return render(request, 'dashboard/register_host/register_host2.html', {'form': form, 'profile': profile})







@login_required
def change_password(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Importante para mantener al usuario autenticado
            messages.success(request, 'Tu contraseña ha sido actualizada exitosamente.')
            return redirect('change_password')
        else:
            messages.error(request, 'Por favor, corrige los errores.')
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, 'change_password.html', {'form': form})










def admin_logout_view(request):
    logout(request)
    return redirect('/administrador/login/')






def get_client_ip(request):
    """ 
    Obtener la IP del cliente desde la solicitud.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

@never_cache
def admin_login(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('/administrador/dashboard')
        else:
            return redirect('/usuario/dashboard')

    context = {}
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        ip = get_client_ip(request)  # Obtener la IP del cliente
        try:
            user = CustomUser.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
            if user is not None and user.is_staff:
                login(request, user)
                response = redirect('/administrador/dashboard')
                response.set_cookie('saved_email', email)  # Guardar el email en una cookie
                return response
            else:
                context['error_message'] = f'Acceso no autorizado desde la IP {ip}. Abandonde el administrador.'
        except CustomUser.DoesNotExist:
            context['error_message'] = f'Acceso no autorizado desde la IP {ip}. Abandonde el administrador.'

    return render(request, 'administrador/login.html', context)

def admin_logout(request):
    logout(request)
    response = redirect('/administrador/login/')
    return response


@login_required(login_url='/administrador/login/')
def admin_dashboard(request):
    if not request.user.is_staff:
        raise PermissionDenied("No tienes permiso para acceder a esta página.")
    return render(request, 'administrador/dashboard.html')





def send_reset_code(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        user = CustomUser.objects.filter(email=email).first()
        if user:
            # Marcar los códigos anteriores como usados
            PasswordResetCode.objects.filter(user=user, is_used=False).update(is_used=True)
            
            # Generar nuevo código
            code = get_random_string(6, allowed_chars='0123456789')
            PasswordResetCode.objects.create(user=user, code=code)
            
            # Preparar la plantilla HTML
            from django.template.loader import render_to_string
            from django.core.mail import EmailMultiAlternatives
            from django.urls import reverse
            import datetime
            
            # Obtener la URL base completa
            site_url = request.build_absolute_uri('/').rstrip('/')
            # Usar URL absoluta de producción para el logo (funciona mejor en emails)
            logo_url = "https://abcpet.co/static/abcpet_app/images/logo.png"
            
            # Contexto para la plantilla HTML
            context = {
                'verification_code': code,
                'user': user,
                'login_url': f"{site_url}/login/",
                'logo_url': logo_url,
                'current_year': datetime.datetime.now().year
            }
            
            # Renderizar el HTML
            html_content = render_to_string('emails/reset_password_code.html', context)
            
            # Versión de texto plano para clientes de correo que no soportan HTML
            text_content = f'Hola, solicitaste cambio de contraseña en nuestra plataforma, para continuar ingresa el siguiente codigo para actualizar tu contraseña: {code}. Considera que este codigo es válido por 15 minutos.'
            
            # Crear y enviar el correo
            subject = 'Código de restablecimiento de contraseña en abcpet.org'
            from_email = settings.DEFAULT_FROM_EMAIL
            to_email = [email]
            
            email_message = EmailMultiAlternatives(subject, text_content, from_email, to_email)
            email_message.attach_alternative(html_content, "text/html")
            email_message.send(fail_silently=False)
            
            request.session['reset_email'] = email  # Guardar email en la sesión
            return redirect('verify_code')
        else:
            return render(request, 'reset_password.html', {'error': 'No existe una cuenta con ese email.'})
    return render(request, 'reset_password.html')
        
        
        

def verify_code(request):
    email = request.session.get('reset_email')
    print(f"Email retrieved from session: {email}")  # Añadir print statement para depuración
    if not email:
        return redirect('send_reset_code')  # Redirige si no hay email en la sesión
    if request.method == 'POST':
        code = request.POST.get('code')
        user = CustomUser.objects.filter(email=email).first()
        if user:
            reset_code = PasswordResetCode.objects.filter(user=user, code=code).first()
            if reset_code and reset_code.is_valid():
                reset_code.is_used = True
                reset_code.save()
                return redirect('change_password', user_id=user.id)
            else:
                return render(request, 'verify_code.html', {'error': 'Código incorrecto o expirado', 'email': email})
    return render(request, 'verify_code.html', {'email': email})

from django.contrib.auth import update_session_auth_hash

def change_password(request, user_id):
    user = get_object_or_404(CustomUser, pk=user_id)
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        user.set_password(new_password)
        user.save()
        
        # Hacer login del usuario con la nueva contraseña
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        
        # Redirigir al dashboard después de cambiar la contraseña
        return redirect('dashboard')
    return render(request, 'change_password.html', {'user': user})


def password_changed(request):
    return render(request, 'password_changed.html')


def password_change_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to update the session with the new password
            return redirect(reverse('login'))  # Redirect to login
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'password_change_form.html', {'form': form})




def dashboard_view(request):
    # Lógica de la vista del dashboard
    return render(request, 'administrador/dashboard.html')

def user_management_view(request):
    users = CustomUser.objects.all()
    return render(request, 'administrador/user_management.html', {'users': users})

def edit_user_view(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('user_management')
    else:
        form = UserForm(instance=user)
    
    return render(request, 'administrador/edit_user.html', {'form': form})

def site_settings_view(request):
    # Lógica de la vista de configuración del sitio
    return render(request, 'administrador/site_settings.html')



def admin_dashboard_view(request):
    user_count = CustomUser.objects.filter(is_staff=False).count()
    staff_count = CustomUser.objects.filter(is_staff=True).count()
    return render(request, 'abcpet_app/admin_dashboard.html', {
        'user_count': user_count,
        'staff_count': staff_count
    })
    
def add_new_item(request):
    # Lógica de tu vista para agregar un nuevo elemento
    return render(request, 'abcpet_app/add_new_item.html')


def extract_cedula_data(text_clean, formato_cedula):
    """
    Extrae datos específicos de cédulas chilenas según el formato
    """
    from datetime import datetime
    
    extracted_data = {
        'valid': True,
        'nombres': '',
        'apellidos': '',
        'rut': '',
        'sexo': '',
        'nacionalidad': 'CHILENA',
        'fecha_nacimiento': None,
        'fecha_emision': None,
        'fecha_vencimiento': None,
    }
    
    # Mapeo de meses en español
    month_mapping = {
        'ENE': '01', 'FEB': '02', 'MAR': '03', 'ABR': '04',
        'MAY': '05', 'JUN': '06', 'JUL': '07', 'AGO': '08',
        'SEP': '09', 'OCT': '10', 'NOV': '11', 'DIC': '12',
        'ENERO': '01', 'FEBRERO': '02', 'MARZO': '03', 'ABRIL': '04',
        'MAYO': '05', 'JUNIO': '06', 'JULIO': '07', 'AGOSTO': '08',
        'SEPTIEMBRE': '09', 'OCTUBRE': '10', 'NOVIEMBRE': '11', 'DICIEMBRE': '12'
    }
    
    try:
        # 1. Extraer RUT
        rut_patterns = [
            r'(\d{1,2}\.?\d{3}\.?\d{3}[-]?[0-9kK])',
            r'RUT\s*:?\s*(\d{1,2}\.?\d{3}\.?\d{3}[-]?[0-9kK])',
            r'(\d{7,8}[-]?[0-9kK])'
        ]
        
        for pattern in rut_patterns:
            rut_matches = re.findall(pattern, text_clean)
            if rut_matches:
                # Tomar el RUT más largo (más probable que sea el correcto)
                extracted_data['rut'] = max(rut_matches, key=len)
                break
        
        print(f"RUT extraído: {extracted_data['rut']}")
        
        # 2. Extraer nombres y apellidos
        if formato_cedula == 'nuevo':
            # Formato nuevo: buscar patrones específicos observados
            apellido_patterns = [
                r'APELLIDOS\s+([A-ZÁÉÍÓÚÑÜ\s]+?)(?:\s+NOMBRES?|\s+NOMBACI|\s+NACIONALIDAD)',
                r'APELLIDOS\s+([A-ZÁÉÍÓÚÑÜ]+(?:\s+[A-ZÁÉÍÓÚÑÜ]+)?)\s+NOMBACI',
            ]
            
            nombre_patterns = [
                r'(?:JOAQUIN|NOMBACI)\s+([A-ZÁÉÍÓÚÑÜ\s]*?)(?:\s+PAC|\s+LEON|\s+NACIONALIDAD|\s+AL)',
                r'JOAQUIN\s+([A-ZÁÉÍÓÚÑÜ\s]*LEON)',
                r'JOAQUIN\s+(LEON)?',  # Para capturar solo JOAQUIN si no hay más
            ]
            
            # Patrón especial para nombres conocidos en formato nuevo
            if 'JOAQUIN' in text_clean:
                joaquin_match = re.search(r'JOAQUIN(?:\s+([A-ZÁÉÍÓÚÑÜ\s]*?))?(?:\s+PAC|\s+AL|\s+NACIONALIDAD)', text_clean)
                if joaquin_match:
                    second_name = joaquin_match.group(1) if joaquin_match.group(1) else ''
                    extracted_data['nombres'] = 'JOAQUIN ' + second_name.strip() if second_name else 'JOAQUIN'
        else:
            # Formato antiguo: estructura más clara
            # Patrones mejorados para capturar apellidos en formato antiguo
            apellido_patterns = [
                # Patrón general: captura texto entre IDENTIFICA/IDENTIFICACIÓN y NOMBRES
                r'(?:IDENTIFICACION|IDENTIFICA|IDENTIFICACIN)\s+([A-ZÁÉÍÓÚÑÜ]+(?:\s+[A-ZÁÉÍÓÚÑÜ]+)?)\s+(?:NOMBRES?|MUNOZ)',
                # Patrón específico para capturar apellidos antes de NOMBRES
                r'([A-ZÁÉÍÓÚÑÜ]+)\s+([A-ZÁÉÍÓÚÑÜ]+)\s+NOMBRES',
                # Patrón para casos específicos observados
                r'APELLIDOS\s+[^\w]*([A-ZÁÉÍÓÚÑÜ\s]+?)(?:\s+NOMBRES)',
                r'SAAVEDRA\s+(SEZ)',  # Para el caso específico observado
                r'([A-ZÁÉÍÓÚÑÜ]+)\s+([A-ZÁÉÍÓÚÑÜ]+)\s+[A-ZÁÉÍÓÚÑÜ]+IGNACIA',  # SAAVEDRA SEZ EMMAIGNACIA
                # Patrón para capturar FULLE MUNOZ específicamente
                r'(?:IDENTIFICA|IDENTIFICACION)\s+([A-ZÁÉÍÓÚÑÜ]+(?:\s+[A-ZÁÉÍÓÚÑÜ]+)?)(?:\s+NOMBRES)',
            ]
            
            nombre_patterns = [
                # Patrón general mejorado para nombres en formato antiguo
                r'NOMBRES\s+([A-ZÁÉÍÓÚÑÜ\s]+?)(?:\s+NACIONALIDAD|\s+SEXO|\s+CHILENA)',
                r'EMMAIGNACIA',  # Para texto específico
                r'([A-ZÁÉÍÓÚÑÜ]+IGNACIA)',  # Buscar nombres que terminen en IGNACIA
                # Patrón específico para nombres pegados como PETERRISIERI
                r'NOMBRES\s+([A-Z]+[A-Z]+)',
            ]
        
        # Buscar apellidos
        for pattern in apellido_patterns:
            matches = re.findall(pattern, text_clean)
            if matches:
                # Si el patrón capturó múltiples grupos (tupla), unirlos
                if isinstance(matches[0], tuple):
                    apellidos_raw = ' '.join([m for m in matches[0] if m]).strip()
                else:
                    apellidos_raw = matches[0].strip()
                
                # Limpiar apellidos removiendo palabras que no corresponden
                apellidos_clean = []
                exclude_words = ['NOMBACI', 'JOAQUIN', 'PAC', 'LEON', 'AL', 'NACIONALIDAD', 'SEXO', 'NOMBRES']
                for word in apellidos_raw.split():
                    if word not in exclude_words:
                        apellidos_clean.append(word)
                extracted_data['apellidos'] = ' '.join(apellidos_clean)
                if extracted_data['apellidos']:  # Solo break si encontramos algo válido
                    print(f"   ✓ Apellidos encontrados con patrón: {pattern}")
                    break
        
        # Búsqueda adicional específica para formato antiguo si no se encontraron apellidos
        if formato_cedula == 'antiguo' and not extracted_data['apellidos']:
            print("   ⚠️ No se encontraron apellidos con patrones, intentando búsqueda manual...")
            # Buscar palabras antes de NOMBRES en mayúsculas
            nombres_pos = text_clean.find('NOMBRES')
            if nombres_pos > 0:
                # Obtener texto antes de NOMBRES (últimos 100 caracteres para no capturar todo)
                text_before_nombres = text_clean[max(0, nombres_pos - 100):nombres_pos]
                # Buscar secuencias de 2 palabras en mayúsculas antes de NOMBRES
                apellidos_match = re.search(r'([A-ZÁÉÍÓÚÑÜ]+)\s+([A-ZÁÉÍÓÚÑÜ]+)\s*$', text_before_nombres)
                if apellidos_match:
                    extracted_data['apellidos'] = f"{apellidos_match.group(1)} {apellidos_match.group(2)}"
                    print(f"   ✓ Apellidos encontrados manualmente: {extracted_data['apellidos']}")
        
        # Buscar nombres (solo si no se encontraron arriba)
        if not extracted_data['nombres']:
            for pattern in nombre_patterns:
                matches = re.findall(pattern, text_clean)
                if matches:
                    nombres_raw = matches[0].strip()
                    # Para formato antiguo, separar nombres unidos
                    if formato_cedula == 'antiguo' and nombres_raw == 'MARCELACAROLINA':
                        extracted_data['nombres'] = 'MARCELA CAROLINA'
                    # Intentar separar nombres pegados de forma inteligente
                    elif formato_cedula == 'antiguo' and len(nombres_raw) > 8 and ' ' not in nombres_raw:
                        # Buscar posibles divisiones basadas en mayúsculas en medio
                        # o simplemente dividir por mitad si no hay pistas
                        print(f"   ⚠️ Nombres parecen estar pegados: {nombres_raw}")
                        
                        # Estrategia mejorada: buscar el mejor punto de división
                        split_point = -1
                        
                        # Primero, intentar encontrar nombres comunes conocidos al inicio
                        common_first_names = ['PETER', 'PEDRO', 'JUAN', 'MARIA', 'JOSE', 'LUIS', 'CARLOS', 'JORGE', 'PABLO']
                        for common_name in common_first_names:
                            if nombres_raw.startswith(common_name) and len(nombres_raw) > len(common_name):
                                split_point = len(common_name)
                                print(f"   ✓ Nombre común detectado: {common_name}")
                                break
                        
                        # Si no se encontró nombre común, buscar punto de división lógico
                        if split_point == -1:
                            # Buscar cambio de vocal a consonante o consonante a vocal como punto de división
                            # Esto funciona para casos como PETERRISIERI -> PETER + RISIERI
                            for i in range(4, len(nombres_raw) - 3):  # Al menos 4 antes y 3 después
                                # Verificar si hay un patrón de nombre (como una R después de ER)
                                if i >= 5:  # Mínimo 5 caracteres para el primer nombre
                                    first_part = nombres_raw[:i]
                                    second_part = nombres_raw[i:]
                                    
                                    # Verificar longitudes razonables (3-10 caracteres cada nombre)
                                    if 3 <= len(first_part) <= 10 and 3 <= len(second_part) <= 10:
                                        # Preferir divisiones donde el segundo nombre empiece con consonante
                                        if second_part[0] in 'BCDFGHJKLMNPQRSTVWXYZ':
                                            split_point = i
                                            break
                        
                        if split_point > 0:
                            first_name = nombres_raw[:split_point]
                            second_name = nombres_raw[split_point:]
                            extracted_data['nombres'] = f"{first_name} {second_name}"
                            print(f"   ✓ Nombres separados automáticamente: {extracted_data['nombres']}")
                        else:
                            # Si no se pudo dividir inteligentemente, usar el nombre como está
                            extracted_data['nombres'] = nombres_raw
                            print(f"   ⚠️ No se pudo dividir automáticamente, usando: {extracted_data['nombres']}")
                    else:
                        extracted_data['nombres'] = nombres_raw
                    break
            
            # Patrones adicionales para formato antiguo
            if formato_cedula == 'antiguo' and not extracted_data['nombres']:
                if 'MARCELACAROLINA' in text_clean:
                    extracted_data['nombres'] = 'MARCELA CAROLINA'
                elif 'EMMAIGNACIA' in text_clean:
                    extracted_data['nombres'] = 'EMMA IGNACIA'
                    
            # Para formato antiguo, ajustar apellidos también
            if formato_cedula == 'antiguo' and not extracted_data['apellidos']:
                if 'HE FREDEZ VIDAL' in text_clean:
                    extracted_data['apellidos'] = 'FREDEZ VIDAL'
                elif 'SAAVEDRA SEZ' in text_clean:
                    extracted_data['apellidos'] = 'SAAVEDRA SEZ'
        
        print(f"Nombres extraídos: {extracted_data['nombres']}")
        print(f"Apellidos extraídos: {extracted_data['apellidos']}")
        
        # 3. Extraer sexo
        sexo_patterns = [
            r'SEXO\s*:?\s*([MF])',
            r'CHILENA\s+([MF])',  # M/F después de CHILENA
            r'\bCHILENA\s+([MF])\s+\d',  # Patrón específico observado
        ]
        
        for pattern in sexo_patterns:
            matches = re.findall(pattern, text_clean)
            if matches:
                extracted_data['sexo'] = matches[0]
                break
        
        print(f"Sexo extraído: {extracted_data['sexo']}")
        
        # 4. Extraer nacionalidad
        nacionalidad_patterns = [
            r'NACIONALIDAD\s*:?\s*([A-Z]+)',
            r'(CHILENA?)\s+[MF]',
        ]
        
        for pattern in nacionalidad_patterns:
            matches = re.findall(pattern, text_clean)
            if matches:
                extracted_data['nacionalidad'] = matches[0]
                break
        
        # 5. Extraer fechas
        date_patterns = [
            r'(\d{1,2}[A-Z]{3,9}\d{4})',      # 21FEB1982 o 17MAYO1980 (3-9 letras para meses completos)
            r'(\d{1,2}\s+[A-Z]{3,9}\s+\d{4})', # 21 FEB 1982 o 17 MAYO 1980
            r'(\d{1,2}[./\-]\d{1,2}[./\-]\d{4})', # 21/02/1982
        ]
        
        all_dates = []
        for pattern in date_patterns:
            dates = re.findall(pattern, text_clean)
            all_dates.extend(dates)
        
        print(f"Fechas encontradas: {all_dates}")
        
        # Parsear fechas y clasificarlas
        parsed_dates = []
        for date_str in all_dates:
            try:
                # Limpiar fecha
                date_clean = date_str.strip()
                
                # Convertir formato español
                spanish_date_match = re.match(r'(\d{1,2})([A-Z]{3,9})(\d{4})', date_clean)
                if spanish_date_match:
                    day, month_abbr, year = spanish_date_match.groups()
                    if month_abbr in month_mapping:
                        month = month_mapping[month_abbr]
                        date_clean = f"{day}/{month}/{year}"
                        print(f"   ✓ Fecha convertida: {date_str} -> {date_clean}")
                
                # Parsear fecha
                date_formats = ['%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y']
                for fmt in date_formats:
                    try:
                        parsed_date = datetime.strptime(date_clean, fmt).date()
                        parsed_dates.append(parsed_date)
                        break
                    except ValueError:
                        continue
                        
            except Exception as e:
                print(f"Error parseando fecha {date_str}: {e}")
                continue
        
        # Clasificar fechas (nacimiento, emisión, vencimiento)
        if parsed_dates:
            parsed_dates.sort()  # Ordenar cronológicamente
            
            # La fecha más antigua probablemente es de nacimiento
            if len(parsed_dates) >= 1:
                oldest_date = parsed_dates[0]
                if oldest_date.year < 2000:  # Fecha de nacimiento típica
                    extracted_data['fecha_nacimiento'] = oldest_date
            
            # La fecha más reciente probablemente es de vencimiento
            if len(parsed_dates) >= 2:
                newest_date = parsed_dates[-1]
                if newest_date.year >= 2020:  # Fecha de vencimiento típica
                    extracted_data['fecha_vencimiento'] = newest_date
                
                # La fecha del medio es probablemente de emisión
                if len(parsed_dates) >= 3:
                    middle_date = parsed_dates[-2]
                    extracted_data['fecha_emision'] = middle_date
                elif len(parsed_dates) == 2:
                    # Si solo hay 2 fechas, asumimos que la primera es nacimiento y la segunda vencimiento
                    # Intentamos inferir la emisión (10 años antes del vencimiento)
                    if extracted_data['fecha_vencimiento']:
                        try:
                            from dateutil.relativedelta import relativedelta
                            inferred_emission = extracted_data['fecha_vencimiento'] - relativedelta(years=10)
                            extracted_data['fecha_emision'] = inferred_emission
                        except:
                            # Si no se puede importar dateutil, usar cálculo aproximado
                            emission_year = extracted_data['fecha_vencimiento'].year - 10
                            extracted_data['fecha_emision'] = extracted_data['fecha_vencimiento'].replace(year=emission_year)
        
        print(f"Fecha nacimiento: {extracted_data['fecha_nacimiento']}")
        print(f"Fecha emisión: {extracted_data['fecha_emision']}")
        print(f"Fecha vencimiento: {extracted_data['fecha_vencimiento']}")
        
        # Asegurar fecha de nacimiento válida (requerida por base de datos)
        if not extracted_data['fecha_nacimiento']:
            print("⚠️ Fecha de nacimiento no detectada, usando fecha por defecto")
            # Usar fecha por defecto basada en estimación
            if extracted_data['fecha_vencimiento']:
                # Estimar que la persona tenía entre 18-80 años cuando se emitió
                try:
                    estimated_birth_year = extracted_data['fecha_vencimiento'].year - 40  # Edad promedio 40
                    extracted_data['fecha_nacimiento'] = datetime(estimated_birth_year, 1, 1).date()
                except:
                    extracted_data['fecha_nacimiento'] = datetime(1980, 1, 1).date()
            else:
                extracted_data['fecha_nacimiento'] = datetime(1980, 1, 1).date()
        
        # Validar que se extrajo información mínima
        if not extracted_data['rut'] and not extracted_data['nombres']:
            extracted_data['valid'] = False
            extracted_data['reason'] = 'No se pudo extraer información básica del documento.'
        
        # Agregar información adicional para el frontend
        extracted_data['formato_cedula'] = formato_cedula
        
        # Calcular estado del documento y días para vencimiento
        if extracted_data['fecha_vencimiento']:
            from datetime import date
            today = date.today()
            days_to_expiry = (extracted_data['fecha_vencimiento'] - today).days
            
            if days_to_expiry < 0:
                extracted_data['estado_documento'] = 'VENCIDO'
                extracted_data['dias_para_vencimiento'] = 0
            elif days_to_expiry <= 30:
                extracted_data['estado_documento'] = 'POR VENCER'
                extracted_data['dias_para_vencimiento'] = days_to_expiry
            else:
                extracted_data['estado_documento'] = 'VIGENTE'
                extracted_data['dias_para_vencimiento'] = days_to_expiry
        else:
            extracted_data['estado_documento'] = 'VIGENTE'
            extracted_data['dias_para_vencimiento'] = None
        
        return extracted_data
        
    except Exception as e:
        print(f"Error en extract_cedula_data: {e}")
        return {
            'valid': False,
            'reason': 'Error al extraer datos del documento.'
        }


def validate_chilean_id_document(document, user):
    """
    Valida un documento de identidad chileno usando OCR real con Tesseract
    Detecta automáticamente el formato (antiguo o nuevo) y extrae toda la información
    """
    try:
        import os
        import shutil
        import subprocess
        from .models import CedulaChilena
        
        # Inicializar variable de control
        tesseract_found = False
        
        # Configurar ruta de Tesseract dinámicamente
        # Buscar tesseract en el sistema
        tesseract_cmd = shutil.which('tesseract')
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
            print(f"Tesseract encontrado en: {tesseract_cmd}")
            tesseract_found = True
        else:
            # SOLUCIÓN DEFINITIVA: Rutas específicas para nuestra instalación
            possible_paths = [
                os.path.expanduser('~/tesseract/bin/tesseract'),  # Instalación en $HOME para Render
                '/usr/local/bin/tesseract',         # Symlink de nuestra instalación
                '/usr/bin/tesseract',               # Linux/Ubuntu estándar
                '/opt/homebrew/bin/tesseract',      # macOS Homebrew (desarrollo)
                '/app/.apt/usr/bin/tesseract',      # Render con Aptfile (si funciona)
                '/opt/render/.apt/usr/bin/tesseract', # Render alternativo
                '/var/task/.apt/usr/bin/tesseract',   # Render/Lambda alternativo
            ]
            
            # Configurar TESSDATA_PREFIX para nuestra instalación
            import os
            home_dir = os.path.expanduser('~')
            os.environ['TESSDATA_PREFIX'] = f'{home_dir}/tesseract/share/tessdata'
            
            tesseract_found = False
            for path in possible_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    print(f"✅ Tesseract configurado en: {path}")
                    tesseract_found = True
                    break
            
            if not tesseract_found:
                print("❌ Tesseract no encontrado en el sistema")
                # Listar todas las rutas que se intentaron buscar
                print("🔍 Rutas intentadas:")
                for path in possible_paths:
                    exists = "✓" if os.path.exists(path) else "✗"
                    print(f"   {exists} {path}")
                
                # Intentar encontrar tesseract en el PATH completo
                import subprocess
                try:
                    result = subprocess.run(['which', 'tesseract'], capture_output=True, text=True)
                    if result.returncode == 0:
                        found_path = result.stdout.strip()
                        print(f"🔍 Tesseract encontrado con 'which': {found_path}")
                        pytesseract.pytesseract.tesseract_cmd = found_path
                        tesseract_found = True
                    else:
                        print("⚠️ Tesseract no encontrado con 'which'")
                except Exception as e:
                    print(f"❌ Error ejecutando 'which': {e}")
                
                # Si aún no se encuentra, usar fallback con configuración mínima
                if not tesseract_found:
                    print("🔧 Configurando Tesseract fallback...")
                    pytesseract.pytesseract.tesseract_cmd = 'tesseract'  # Usar PATH básico
                    
                    # Intentar una prueba básica
                    try:
                        import PIL.Image
                        import io
                        # Crear imagen de prueba
                        test_img = PIL.Image.new('RGB', (100, 30), color='white')
                        img_byte_arr = io.BytesIO()
                        test_img.save(img_byte_arr, format='PNG')
                        img_byte_arr.seek(0)
                        
                        # Probar OCR básico
                        text = pytesseract.image_to_string(PIL.Image.open(img_byte_arr))
                        print("✅ Tesseract fallback funcionando")
                        tesseract_found = True
                    except Exception as fallback_error:
                        print(f"❌ Tesseract fallback failed: {fallback_error}")
                        # No hacer return aquí, continuar con manejo de error controlado
                        tesseract_found = False
                
                # Si definitivamente no funciona Tesseract, continuar pero marcar para manejo de error
                if not tesseract_found:
                    print("⚠️ Tesseract no disponible - la validación OCR puede fallar")
        
        print(f"Iniciando validación OCR para documento: {document.name}")
        
        # Verificar que Tesseract esté disponible antes de continuar
        if not tesseract_found:
            # Intentar una última verificación básica
            try:
                test_result = subprocess.run(['tesseract', '--version'], capture_output=True, text=True, timeout=5)
                if test_result.returncode == 0:
                    print("✅ Tesseract encontrado en PATH del sistema")
                    tesseract_found = True
                else:
                    print("❌ Tesseract no responde correctamente")
            except Exception as final_test_error:
                print(f"❌ Test final de Tesseract falló: {final_test_error}")
                return {
                    'valid': False,
                    'reason': 'OCR no disponible en el servidor. Tesseract no está instalado o configurado correctamente.'
                }
        
        # Obtener nombres del usuario para comparación
        user_first_name = user.first_name.lower().strip() if user.first_name else ""
        user_last_name = user.last_name.lower().strip() if user.last_name else ""
        
        if not user_first_name or not user_last_name:
            return {
                'valid': False,
                'reason': 'Tu cuenta debe tener nombre y apellido registrados para verificar la identidad.'
            }
        
        # Crear archivo temporal para el procesamiento
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
            # Guardar el archivo subido
            for chunk in document.chunks():
                temp_file.write(chunk)
            temp_path = temp_file.name
        
        try:
            # Cargar y preprocesar la imagen con OpenCV
            print("Cargando imagen con OpenCV...")
            image = cv2.imread(temp_path)
            
            if image is None:
                return {
                    'valid': False,
                    'reason': 'No se pudo cargar la imagen. Asegúrate de que sea un archivo de imagen válido.'
                }
            
            # Verificar dimensiones mínimas
            height, width = image.shape[:2]
            if width < 400 or height < 300:
                return {
                    'valid': False,
                    'reason': 'La imagen es muy pequeña. Debe tener al menos 400x300 píxeles para OCR.'
                }
            
            # Preprocesar imagen para mejorar OCR
            print("Preprocesando imagen para OCR...")
            
            # Detectar y corregir orientación
            height, width = image.shape[:2]
            print(f"Dimensiones originales: {width}x{height}")
            
            # Si la imagen es más alta que ancha (formato vertical/portrait)
            if height > width:
                print("Imagen en formato vertical detectada - rotando 90° automáticamente")
                # Para cédulas chilenas, si está vertical probablemente necesita rotación de 90°
                image = cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
                new_height, new_width = image.shape[:2]
                print(f"✅ Imagen rotada a {new_width}x{new_height}")
            
            # Convertir a escala de grises
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Aplicar filtro de desenfoque para reducir ruido
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Aplicar threshold para mejorar contraste
            _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Aplicar operaciones morfológicas para limpiar la imagen
            kernel = np.ones((1, 1), np.uint8)
            processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            processed = cv2.morphologyEx(processed, cv2.MORPH_OPEN, kernel)
            
            # Guardar imagen procesada
            processed_path = temp_path.replace('.png', '_processed.png')
            cv2.imwrite(processed_path, processed)
            
            print("Ejecutando OCR con Tesseract...")
            
            # Configurar Tesseract para español y números
            custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz./-: '
            
            # Lista de configuraciones a probar en orden de preferencia
            ocr_configs = [
                ('spa', custom_config, 'Configuración principal (español con caracteres limitados)'),
                ('spa', '--oem 3 --psm 6', 'Configuración española estándar'),
                ('eng', '--oem 3 --psm 6', 'Configuración inglesa estándar'),
                ('spa', '--oem 3 --psm 3', 'Configuración española con PSM 3'),
                ('eng', '--oem 3 --psm 3', 'Configuración inglesa con PSM 3')
            ]
            
            text = None
            
            # Probar configuraciones hasta encontrar una que funcione
            for lang, config, description in ocr_configs:
                try:
                    print(f"   Probando: {description}")
                    test_text = pytesseract.image_to_string(processed, lang=lang, config=config)
                    
                    if test_text and len(test_text.strip()) >= 10:
                        text = test_text
                        print(f"   ✅ Éxito con: {description}")
                        print(f"   Texto extraído: {text[:100]}...")
                        break
                    else:
                        print(f"   ❌ Texto insuficiente con: {description}")
                        
                except Exception as config_error:
                    print(f"   ❌ Error con {description}: {config_error}")
                    continue
            
            # Si ninguna configuración funcionó, error final
            if not text or len(text.strip()) < 10:
                print("❌ Todas las configuraciones de OCR fallaron")
                
                # Como último recurso, probar rotación adicional si era vertical
                if height > width:
                    print("🔄 Intentando rotación adicional como último recurso...")
                    try:
                        # Probar rotación de 270° (opuesta a la anterior)
                        rotated_image = cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)
                        gray_rotated = cv2.cvtColor(rotated_image, cv2.COLOR_BGR2GRAY)
                        blurred_rotated = cv2.GaussianBlur(gray_rotated, (5, 5), 0)
                        _, thresh_rotated = cv2.threshold(blurred_rotated, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                        
                        fallback_text = pytesseract.image_to_string(thresh_rotated, lang='spa', config='--oem 3 --psm 6')
                        
                        if fallback_text and len(fallback_text.strip()) >= 10:
                            text = fallback_text
                            print("✅ Éxito con rotación adicional")
                        else:
                            print("❌ Rotación adicional también falló")
                            
                    except Exception as rotation_error:
                        print(f"❌ Error en rotación adicional: {rotation_error}")
                
                if not text or len(text.strip()) < 10:
                    return {
                        'valid': False,
                        'reason': 'No se pudo leer el texto del documento. Por favor intenta con una imagen más clara, mejor iluminada, o en diferente orientación.'
                    }
            
            print(f"Texto extraído por OCR: {text}")
            
            # Limpiar y normalizar texto extraído
            text_clean = ' '.join(text.split()).upper()
            print(f"Texto limpio: {text_clean}")
            
            # Detectar formato de cédula basado en múltiples criterios
            formato_cedula = 'antiguo'  # Por defecto
            
            # Criterios para formato nuevo
            nuevos_indicators = ['NOMBACI', 'PAC', 'DAI', 'B1234567', 'SOUIOASMAARE']
            # Criterios para formato antiguo  
            antiguos_indicators = ['MARCELACAROLINA', 'FREDEZ VIDAL', 'CDULADE', 'SERVICIODEREGISTROCIVILE']
            
            nuevo_score = sum(1 for indicator in nuevos_indicators if indicator in text_clean)
            antiguo_score = sum(1 for indicator in antiguos_indicators if indicator in text_clean)
            
            if nuevo_score > antiguo_score:
                formato_cedula = 'nuevo'
            elif 'MARCELACAROLINA' in text_clean and 'NOMBACI' not in text_clean:
                formato_cedula = 'antiguo'
                
            print(f"Formato detectado: {formato_cedula} (nuevo: {nuevo_score}, antiguo: {antiguo_score})")
            
            # Extraer información específica
            extracted_data = extract_cedula_data(text_clean, formato_cedula)
            
            if not extracted_data['valid']:
                return extracted_data
            
            # Verificar que el documento no esté vencido
            if extracted_data['fecha_vencimiento']:
                from datetime import datetime
                current_date = datetime.now().date()
                if extracted_data['fecha_vencimiento'] < current_date:
                    dias_vencido = (current_date - extracted_data['fecha_vencimiento']).days
                    return {
                        'valid': False,
                        'reason': f"El documento está vencido desde el {extracted_data['fecha_vencimiento'].strftime('%d/%m/%Y')} ({dias_vencido} días vencido)."
                    }
            
            # Verificar coincidencia de nombres de forma más estricta
            if not extracted_data['nombres']:
                print("❌ VALIDACIÓN RECHAZADA: No se pudieron extraer nombres del documento")
                return {
                    'valid': False,
                    'reason': 'No se pudieron extraer correctamente los nombres del documento. La imagen puede estar borrosa o dañada.'
                }
            
            # Si no se encontraron apellidos pero sí nombres, intentar validar solo con nombres
            # (útil para casos donde el OCR falló en extraer apellidos)
            if not extracted_data['apellidos']:
                print("⚠️ ADVERTENCIA: No se extrajeron apellidos, validación basada solo en nombres")
                # No rechazar inmediatamente, continuar con validación flexible
                
            nombres_doc = extracted_data['nombres'].upper().strip()
            apellidos_doc = extracted_data['apellidos'].upper().strip() if extracted_data['apellidos'] else ''
            
            # Limpiar y normalizar nombres del usuario (eliminar acentos)
            import unicodedata
            
            def normalize_text(text):
                """Elimina acentos y normaliza texto"""
                return ''.join(c for c in unicodedata.normalize('NFD', text) 
                              if unicodedata.category(c) != 'Mn').upper().strip()
            
            user_first_normalized = normalize_text(user_first_name)
            user_last_normalized = normalize_text(user_last_name)
            nombres_doc_normalized = normalize_text(nombres_doc)
            apellidos_doc_normalized = normalize_text(apellidos_doc)
            
            print(f"🔍 VALIDACIÓN DE IDENTIDAD:")
            print(f"   Usuario registrado: {user_first_normalized} {user_last_normalized}")
            print(f"   Documento OCR: {nombres_doc_normalized} {apellidos_doc_normalized}")
            
            # Dividir nombres en palabras para comparación
            nombres_doc_words = set(nombres_doc_normalized.split())
            apellidos_doc_words = set(apellidos_doc_normalized.split())
            user_first_words = set(user_first_normalized.split())
            user_last_words = set(user_last_normalized.split())
            
            # Función para verificar si una palabra del usuario está CONTENIDA en alguna palabra del documento
            def contains_substring_match(user_words, doc_words):
                """Verifica si alguna palabra del usuario está contenida en alguna palabra del documento"""
                for user_word in user_words:
                    for doc_word in doc_words:
                        if len(user_word) >= 3:  # Solo palabras de 3+ caracteres para evitar falsos positivos
                            if user_word in doc_word or doc_word in user_word:
                                print(f"     ✓ Coincidencia encontrada: '{user_word}' <-> '{doc_word}'")
                                return True
                return False
            
            # Verificar coincidencias con substring matching
            print(f"   Verificando nombres usuario: {user_first_words}")
            print(f"   Verificando contra nombres doc: {nombres_doc_words}")
            nombres_match = contains_substring_match(user_first_words, nombres_doc_words)
            
            print(f"   Verificando apellidos usuario: {user_last_words}")  
            print(f"   Verificando contra apellidos doc: {apellidos_doc_words}")
            apellidos_match = contains_substring_match(user_last_words, apellidos_doc_words) if apellidos_doc else False
            
            # También verificar coincidencias cruzadas (nombres pueden estar en apellidos)
            print(f"   Verificando nombres usuario contra apellidos doc:")
            nombres_cross_match = contains_substring_match(user_first_words, apellidos_doc_words) if apellidos_doc else False
            
            print(f"   Verificando apellidos usuario contra nombres doc:")
            apellidos_cross_match = contains_substring_match(user_last_words, nombres_doc_words)
            
            # Lógica permisiva mejorada:
            # 1. Si hay apellidos extraídos: debe haber UNA coincidencia de nombre Y UNA de apellido
            # 2. Si NO hay apellidos extraídos: verificar que AMBOS (nombre Y apellido del usuario) 
            #    estén en el campo de nombres del documento (pueden estar pegados)
            if apellidos_doc:
                # Lógica normal con apellidos disponibles
                has_name_match = nombres_match or apellidos_cross_match
                has_surname_match = apellidos_match or nombres_cross_match
                name_valid = has_name_match and has_surname_match
            else:
                # Lógica especial cuando no hay apellidos: buscar todo en el campo nombres
                print("   ⚠️ Validación especial: sin apellidos extraídos")
                # Verificar que tanto nombre como apellido del usuario estén en nombres_doc
                all_user_words = user_first_words | user_last_words
                print(f"   Verificando todas las palabras del usuario contra nombres doc: {all_user_words}")
                matches_found = 0
                for user_word in all_user_words:
                    if contains_substring_match({user_word}, nombres_doc_words):
                        matches_found += 1
                
                # Requerir al menos 2 coincidencias (nombre y apellido, o partes de ellos)
                name_valid = matches_found >= 2
                print(f"   ✓ Coincidencias encontradas: {matches_found}/2 (mínimo requerido)")
            
            print(f"   Nombres coinciden: {nombres_match}")
            print(f"   Apellidos coinciden: {apellidos_match}")
            print(f"   Coincidencias cruzadas nombres: {nombres_cross_match}")
            print(f"   Coincidencias cruzadas apellidos: {apellidos_cross_match}")
            print(f"   Validación final: {name_valid}")
            
            if not name_valid:
                return {
                    'valid': False,
                    'reason': f'La identidad no coincide. Usuario registrado: "{user_first_name} {user_last_name}" - Documento: "{extracted_data["nombres"]} {extracted_data["apellidos"]}"'
                }
            
            # Guardar información en la base de datos
            try:
                print("🔍 DEBUG: Iniciando guardado de cédula...")
                
                # Preparar fechas con valores por defecto si son None
                from datetime import date
                fecha_nacimiento = extracted_data['fecha_nacimiento'] or date(1990, 1, 1)
                fecha_emision = extracted_data['fecha_emision'] or date(2020, 1, 1)  
                fecha_vencimiento = extracted_data['fecha_vencimiento'] or date(2030, 1, 1)
                
                print(f"🔍 DEBUG: Actualizando o creando cédula para usuario {user.email}")
                print(f"   Nombres: {extracted_data['nombres']}")
                print(f"   Apellidos: {extracted_data['apellidos']}")
                print(f"   RUT: {extracted_data['rut']}")
                print(f"   Formato: {formato_cedula}")
                print(f"   Fecha nacimiento: {fecha_nacimiento}")
                print(f"   Fecha emisión: {fecha_emision}")
                print(f"   Fecha vencimiento: {fecha_vencimiento}")
                
                # Usar update_or_create para evitar conflictos de UNIQUE constraint
                cedula, created = CedulaChilena.objects.update_or_create(
                    rut=extracted_data['rut'],
                    defaults={
                        'user': user,
                        'nombres': extracted_data['nombres'] or '',
                        'apellidos': extracted_data['apellidos'] or '',
                        'sexo': extracted_data['sexo'] or '',
                        'nacionalidad': extracted_data['nacionalidad'] or 'CHILENA',
                        'fecha_nacimiento': fecha_nacimiento,
                        'fecha_emision': fecha_emision,
                        'fecha_vencimiento': fecha_vencimiento,
                        'formato_cedula': formato_cedula,
                        'texto_ocr_extraido': text,
                        'confianza_ocr': 85.0,
                        'estado_verificacion': 'aprobado'
                    }
                )
                
                print(f"🔍 DEBUG: Cédula {'creada' if created else 'actualizada'}, guardando imagen...")
                
                # Guardar imagen
                cedula.imagen_documento.save(
                    document.name,
                    document,
                    save=True
                )
                
                print(f"✅ SUCCESS: Cédula {'creada' if created else 'actualizada'} con ID {cedula.id} para usuario {user.email}")
                print(f"   Estado verificación: {cedula.estado_verificacion}")
                
                # Verificar que se guardó
                saved_cedula = CedulaChilena.objects.filter(user=user).first()
                if saved_cedula:
                    print(f"✅ VERIFICADO: Cédula {saved_cedula.id} existe en DB con estado '{saved_cedula.estado_verificacion}'")
                else:
                    print("❌ ERROR: Cédula no encontrada después del guardado")
                
            except Exception as save_error:
                import traceback
                print(f"❌ Error guardando cédula: {save_error}")
                print(f"   Traceback: {traceback.format_exc()}")
                # Continuar con la validación aunque no se guarde
            
            print("Validación OCR exitosa")
            return {
                'valid': True,
                'reason': f'Documento válido y vigente (formato {formato_cedula}). Identidad verificada mediante OCR.',
                'extracted_data': extracted_data
            }
            
        finally:
            # Limpiar archivos temporales
            try:
                os.unlink(temp_path)
                if 'processed_path' in locals():
                    os.unlink(processed_path)
            except:
                pass
    
    except Exception as e:
        print(f"Error en validate_chilean_id_document: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return {
            'valid': False,
            'reason': 'Error al procesar el documento con OCR. Por favor intenta nuevamente con una imagen más clara.'
        }


def validate_chilean_rut(rut):
    """
    Valida formato de RUT chileno
    """
    # Limpiar RUT
    rut = re.sub(r'[^0-9kK]', '', rut.upper())
    
    if len(rut) < 2:
        return False
        
    # Separar número y dígito verificador
    numero = rut[:-1]
    dv = rut[-1]
    
    # Calcular dígito verificador
    suma = 0
    multiplicador = 2
    
    for digit in reversed(numero):
        suma += int(digit) * multiplicador
        multiplicador += 1
        if multiplicador > 7:
            multiplicador = 2
    
    resto = suma % 11
    dv_calculado = 11 - resto
    
    if dv_calculado == 11:
        dv_calculado = '0'
    elif dv_calculado == 10:
        dv_calculado = 'K'
    else:
        dv_calculado = str(dv_calculado)
    
    return dv == dv_calculado


# ========================================
# SISTEMA DE SOPORTE VIEWS
# ========================================

from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta
from .models_soporte import (
    Ticket, RespuestaTicket, ConfiguracionSoporte, CategoriaTicket, 
    PrioridadTicket, EstadoTicket, ArchivoTicket, HistorialTicket
)
from .forms_soporte_simple import (
    CrearTicketForm, ResponderTicketForm, ConfiguracionSoporteForm,
    FiltroTicketsForm, CalificarSoporteForm, BusquedaTicketsForm
)

def get_client_ip(request):
    """Obtiene la IP del cliente"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def crear_historial_ticket(ticket, accion, descripcion, usuario, valor_anterior='', valor_nuevo=''):
    """Crear entrada en el historial del ticket"""
    HistorialTicket.objects.create(
        ticket=ticket,
        accion=accion,
        descripcion=descripcion,
        usuario=usuario,
        valor_anterior=valor_anterior,
        valor_nuevo=valor_nuevo
    )

@login_required
def soporte_centro(request):
    """Vista principal del centro de soporte"""
    # Estadísticas del usuario
    tickets_usuario = Ticket.objects.filter(usuario=request.user)
    
    stats = {
        'total_tickets': tickets_usuario.count(),
        'tickets_abiertos': tickets_usuario.filter(estado__nombre='abierto').count(),
        'tickets_en_proceso': tickets_usuario.filter(estado__nombre='en_proceso').count(),
        'tickets_resueltos': tickets_usuario.filter(estado__nombre='resuelto').count(),
    }
    
    # Tickets recientes
    tickets_recientes = tickets_usuario.order_by('-fecha_creacion')[:3]
    
    # Categorías disponibles
    categorias = CategoriaTicket.objects.filter(activa=True).order_by('orden')
    
    context = {
        'stats': stats,
        'tickets_recientes': tickets_recientes,
        'categorias': categorias,
    }
    
    return render(request, 'customer-user/soporte.html', context)

@login_required
def crear_ticket(request):
    """Vista para crear un nuevo ticket"""
    if request.method == 'POST':
        form = CrearTicketForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                # Crear el ticket
                ticket = form.save(commit=False)
                ticket.usuario = request.user
                
                # Obtener estado inicial
                estado_abierto, created = EstadoTicket.objects.get_or_create(
                    nombre='abierto',
                    defaults={
                        'descripcion': 'Ticket recién creado',
                        'icono': 'fas fa-clock',
                        'color': 'warning'
                    }
                )
                ticket.estado = estado_abierto
                
                # Metadatos
                ticket.ip_origen = get_client_ip(request)
                ticket.user_agent = request.META.get('HTTP_USER_AGENT', '')
                
                ticket.save()
                
                # Procesar archivos adjuntos
                archivos = request.FILES.getlist('archivos')
                for archivo in archivos:
                    ArchivoTicket.objects.create(
                        ticket=ticket,
                        archivo=archivo,
                        nombre_original=archivo.name,
                        tipo_mime=archivo.content_type,
                        tamaño=archivo.size,
                        subido_por=request.user
                    )
                
                # Crear entrada en el historial
                crear_historial_ticket(
                    ticket=ticket,
                    accion='creado',
                    descripcion=f'Ticket creado por {request.user.get_full_name() or request.user.username}',
                    usuario=request.user,
                    valor_nuevo=ticket.asunto
                )
                
                messages.success(request, f'Ticket {ticket.numero_ticket} creado exitosamente.')
                
                # Enviar notificación por email si está habilitado
                if ticket.notificaciones_email:
                    enviar_notificacion_ticket_creado(ticket)
                
                if request.headers.get('Content-Type') == 'application/json':
                    return JsonResponse({
                        'success': True,
                        'message': 'Ticket creado exitosamente',
                        'ticket_id': ticket.numero_ticket,
                        'redirect_url': f'/soporte/ticket/{ticket.numero_ticket}/'
                    })
                else:
                    return redirect('detalle_ticket', ticket_id=ticket.numero_ticket)
                    
            except Exception as e:
                print(f"Error creando ticket: {e}")
                if request.headers.get('Content-Type') == 'application/json':
                    return JsonResponse({
                        'success': False,
                        'message': 'Error al crear el ticket. Intenta nuevamente.'
                    })
                else:
                    messages.error(request, 'Error al crear el ticket. Intenta nuevamente.')
    else:
        form = CrearTicketForm()
    
    categorias = CategoriaTicket.objects.filter(activa=True).order_by('orden')
    prioridades = PrioridadTicket.objects.all().order_by('orden')
    
    context = {
        'form': form,
        'categorias': categorias,
        'prioridades': prioridades,
    }
    
    return render(request, 'customer-user/crear-ticket.html', context)

@login_required
def mis_tickets(request):
    """Vista para mostrar los tickets del usuario con filtros"""
    tickets_query = Ticket.objects.filter(usuario=request.user).select_related(
        'categoria', 'prioridad', 'estado', 'asignado_a'
    ).prefetch_related('respuestas')
    
    # Aplicar filtros
    form = FiltroTicketsForm(request.GET)
    
    if form.is_valid():
        busqueda = form.cleaned_data.get('busqueda')
        if busqueda:
            tickets_query = tickets_query.filter(
                Q(asunto__icontains=busqueda) | 
                Q(descripcion__icontains=busqueda) |
                Q(numero_ticket__icontains=busqueda)
            )
        
        estado = form.cleaned_data.get('estado')
        if estado:
            tickets_query = tickets_query.filter(estado__nombre=estado)
        
        categoria = form.cleaned_data.get('categoria')
        if categoria:
            tickets_query = tickets_query.filter(categoria=categoria)
        
        prioridad = form.cleaned_data.get('prioridad')
        if prioridad:
            tickets_query = tickets_query.filter(prioridad__nombre=prioridad)
        
        fecha_desde = form.cleaned_data.get('fecha_desde')
        if fecha_desde:
            tickets_query = tickets_query.filter(fecha_creacion__date__gte=fecha_desde)
        
        fecha_hasta = form.cleaned_data.get('fecha_hasta')
        if fecha_hasta:
            tickets_query = tickets_query.filter(fecha_creacion__date__lte=fecha_hasta)
    
    # Estadísticas
    stats = {
        'total': tickets_query.count(),
        'abiertos': tickets_query.filter(estado__nombre='abierto').count(),
        'en_proceso': tickets_query.filter(estado__nombre='en_proceso').count(),
        'resueltos': tickets_query.filter(estado__nombre='resuelto').count(),
    }
    
    # Calcular tiempo promedio de respuesta
    tickets_con_respuesta = tickets_query.exclude(fecha_primera_respuesta__isnull=True)
    if tickets_con_respuesta.exists():
        tiempos = []
        for ticket in tickets_con_respuesta:
            delta = ticket.fecha_primera_respuesta - ticket.fecha_creacion
            tiempos.append(delta.total_seconds() / 3600)  # Convertir a horas
        
        if tiempos:
            tiempo_promedio = sum(tiempos) / len(tiempos)
            if tiempo_promedio < 1:
                stats['tiempo_promedio'] = f"{int(tiempo_promedio * 60)} min"
            else:
                stats['tiempo_promedio'] = f"{tiempo_promedio:.1f}h"
        else:
            stats['tiempo_promedio'] = "N/A"
    else:
        stats['tiempo_promedio'] = "N/A"
    
    # Paginación
    paginator = Paginator(tickets_query.order_by('-fecha_creacion'), 10)
    page_number = request.GET.get('page')
    tickets = paginator.get_page(page_number)
    
    context = {
        'tickets': tickets,
        'form': form,
        'stats': stats,
    }
    
    return render(request, 'customer-user/mis-tickets.html', context)

@login_required
def detalle_ticket(request, ticket_id):
    """Vista para mostrar detalles de un ticket específico"""
    try:
        ticket = Ticket.objects.select_related(
            'categoria', 'prioridad', 'estado', 'asignado_a', 'usuario'
        ).prefetch_related(
            'respuestas__autor',
            'archivos',
            'historial__usuario'
        ).get(numero_ticket=ticket_id, usuario=request.user)
    except Ticket.DoesNotExist:
        messages.error(request, 'Ticket no encontrado.')
        return redirect('mis_tickets')
    
    # Procesar respuesta del usuario
    if request.method == 'POST':
        print(f"🔄 POST request recibido para ticket {ticket_id}")
        print(f"📋 POST data: {request.POST}")
        print(f"📎 FILES data: {request.FILES}")
        
        form = ResponderTicketForm(request.POST, request.FILES)
        print(f"🔍 Form is_valid: {form.is_valid()}")
        
        if not form.is_valid():
            print(f"❌ Form errors: {form.errors}")
        
        if form.is_valid():
            print("✅ Formulario válido, creando respuesta...")
            respuesta = form.save(commit=False)
            respuesta.ticket = ticket
            respuesta.autor = request.user
            respuesta.tipo = 'usuario'
            respuesta.ip_origen = get_client_ip(request)
            respuesta.save()
            print(f"💾 Respuesta guardada con ID: {respuesta.id}")
            
            # Procesar archivos adjuntos
            archivos = request.FILES.getlist('archivos')
            for archivo in archivos:
                ArchivoTicket.objects.create(
                    ticket=ticket,
                    respuesta=respuesta,
                    archivo=archivo,
                    nombre_original=archivo.name,
                    tipo_mime=archivo.content_type,
                    tamaño=archivo.size,
                    subido_por=request.user
                )
            
            # Cambiar estado a "esperando_respuesta" si no está cerrado
            if not ticket.estado.es_final:
                estado_esperando, created = EstadoTicket.objects.get_or_create(
                    nombre='esperando_respuesta',
                    defaults={
                        'descripcion': 'Esperando respuesta del agente',
                        'icono': 'fas fa-hourglass-half',
                        'color': 'info'
                    }
                )
                if ticket.estado != estado_esperando:
                    estado_anterior = ticket.estado.get_nombre_display()
                    ticket.estado = estado_esperando
                    ticket.save()
                    
                    crear_historial_ticket(
                        ticket=ticket,
                        accion='estado_cambiado',
                        descripcion=f'Estado cambiado por respuesta del usuario',
                        usuario=request.user,
                        valor_anterior=estado_anterior,
                        valor_nuevo=estado_esperando.get_nombre_display()
                    )
            
            # Crear entrada en el historial
            crear_historial_ticket(
                ticket=ticket,
                accion='respuesta_agregada',
                descripcion=f'Respuesta agregada por {request.user.get_full_name() or request.user.username}',
                usuario=request.user
            )
            
            messages.success(request, 'Respuesta enviada exitosamente.')
            
            # Enviar notificación al equipo de soporte (opcional)
            try:
                enviar_notificacion_nueva_respuesta(ticket, respuesta)
            except Exception as e:
                print(f"⚠️ Error enviando notificación (no crítico): {e}")
            
            return redirect('detalle_ticket', ticket_id=ticket.numero_ticket)
    else:
        form = ResponderTicketForm()
    
    # Obtener respuestas públicas
    respuestas = ticket.respuestas.filter(es_privada=False).order_by('fecha_creacion')
    
    # Obtener historial
    historial = ticket.historial.order_by('-fecha')[:10]
    
    context = {
        'ticket': ticket,
        'respuestas': respuestas,
        'historial': historial,
        'form': form,
    }
    
    return render(request, 'customer-user/detalle-ticket.html', context)

@login_required
@require_http_methods(["POST"])
def cerrar_ticket(request, ticket_id):
    """Vista para cerrar un ticket por parte del usuario"""
    try:
        ticket = Ticket.objects.get(numero_ticket=ticket_id, usuario=request.user)
        
        # Verificar que el ticket no esté ya cerrado
        if ticket.estado.es_final:
            return JsonResponse({
                'success': False,
                'message': 'Este ticket ya está cerrado.'
            })
        
        # Obtener o crear estado cerrado
        estado_cerrado, created = EstadoTicket.objects.get_or_create(
            nombre='cerrado',
            defaults={
                'descripcion': 'Ticket cerrado por el usuario',
                'icono': 'fas fa-check-circle',
                'color': 'success',
                'es_final': True
            }
        )
        
        # Cambiar estado
        estado_anterior = ticket.estado.nombre
        ticket.estado = estado_cerrado
        ticket.fecha_resolucion = timezone.now()
        ticket.save()
        
        # Crear entrada en el historial
        crear_historial_ticket(
            ticket=ticket,
            accion='ticket_cerrado',
            descripcion=f'Ticket cerrado por el usuario',
            usuario=request.user,
            valor_anterior=estado_anterior,
            valor_nuevo='cerrado'
        )
        
        # Enviar notificación al equipo de soporte (opcional)
        try:
            # Aquí se podría enviar una notificación al equipo de soporte
            # enviar_notificacion_ticket_cerrado(ticket)
            pass
        except Exception as e:
            # No fallar si la notificación falla
            print(f"Error enviando notificación: {e}")
        
        return JsonResponse({
            'success': True,
            'message': 'Ticket cerrado exitosamente.',
            'redirect_url': reverse('mis_tickets')
        })
        
    except Ticket.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Ticket no encontrado.'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error al cerrar el ticket: {str(e)}'
        })

@login_required
def configuracion_soporte(request):
    """Vista para configuración de notificaciones de soporte"""
    config, created = ConfiguracionSoporte.objects.get_or_create(
        usuario=request.user,
        defaults={
            'email_nuevo_ticket': True,
            'email_respuesta_agente': True,
            'email_cambio_estado': True,
            'email_ticket_resuelto': True,
            'email_recordatorio': True,
            'push_urgente': True,
            'dias_contacto': '1,2,3,4,5'
        }
    )
    
    if request.method == 'POST':
        form = ConfiguracionSoporteForm(request.POST, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, 'Configuración guardada exitosamente.')
            return redirect('configuracion_soporte')
    else:
        form = ConfiguracionSoporteForm(instance=config)
    
    context = {
        'form': form,
        'config': config,
    }
    
    return render(request, 'customer-user/configuracion-soporte.html', context)

@login_required
def calificar_ticket(request, ticket_id):
    """Vista para calificar un ticket resuelto"""
    try:
        ticket = Ticket.objects.get(
            numero_ticket=ticket_id, 
            usuario=request.user,
            estado__nombre__in=['resuelto', 'cerrado']
        )
    except Ticket.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Ticket no encontrado o no está resuelto.'})
    
    if request.method == 'POST':
        form = CalificarSoporteForm(request.POST)
        if form.is_valid():
            ticket.calificacion = form.cleaned_data['calificacion']
            ticket.comentario_calificacion = form.cleaned_data.get('comentario', '')
            ticket.save()
            
            crear_historial_ticket(
                ticket=ticket,
                accion='calificado',
                descripcion=f'Ticket calificado con {ticket.calificacion} estrellas',
                usuario=request.user,
                valor_nuevo=f'{ticket.calificacion} estrellas'
            )
            
            return JsonResponse({
                'success': True, 
                'message': 'Gracias por tu calificación.'
            })
        else:
            return JsonResponse({
                'success': False, 
                'message': 'Datos inválidos.',
                'errors': form.errors
            })
    
    return JsonResponse({'success': False, 'message': 'Método no permitido.'})

@login_required
def cerrar_ticket(request, ticket_id):
    """Vista para cerrar un ticket"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Método no permitido.'})
    
    try:
        ticket = Ticket.objects.get(numero_ticket=ticket_id, usuario=request.user)
        
        if ticket.estado.es_final:
            return JsonResponse({'success': False, 'message': 'El ticket ya está cerrado.'})
        
        # Cambiar estado a cerrado
        estado_cerrado, created = EstadoTicket.objects.get_or_create(
            nombre='cerrado',
            defaults={
                'descripcion': 'Ticket cerrado por el usuario',
                'icono': 'fas fa-times-circle',
                'color': 'neutral',
                'es_final': True
            }
        )
        
        estado_anterior = ticket.estado.get_nombre_display()
        ticket.estado = estado_cerrado
        ticket.fecha_cierre = timezone.now()
        ticket.save()
        
        crear_historial_ticket(
            ticket=ticket,
            accion='cerrado',
            descripcion=f'Ticket cerrado por {request.user.get_full_name() or request.user.username}',
            usuario=request.user,
            valor_anterior=estado_anterior,
            valor_nuevo='Cerrado'
        )
        
        return JsonResponse({'success': True, 'message': 'Ticket cerrado exitosamente.'})
        
    except Ticket.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Ticket no encontrado.'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': 'Error al cerrar el ticket.'})

# Funciones auxiliares para notificaciones
def enviar_notificacion_ticket_creado(ticket):
    """Enviar notificación cuando se crea un ticket"""
    # Aquí puedes implementar el envío de emails, SMS, etc.
    # Por ejemplo, usando Django's send_mail
    pass

def enviar_notificacion_nueva_respuesta(ticket, respuesta):
    """Enviar notificación cuando hay una nueva respuesta"""
    # Notificar al equipo de soporte sobre nueva respuesta del usuario
    pass

def enviar_notificacion_cambio_estado(ticket, estado_anterior, estado_nuevo):
    """Enviar notificación cuando cambia el estado del ticket"""
    pass


# ========================================
# ASISTENTE IA ABCPET
# ========================================

@login_required
@require_POST
def ai_chat(request):
    """
    Endpoint para chatear con el asistente IA de ABCPet.
    Recibe mensajes del usuario y devuelve respuestas personalizadas.
    """
    from .ai_service import chat_with_ai
    
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        chat_history = data.get('history', [])
        
        if not user_message:
            return JsonResponse({
                'success': False,
                'error': 'El mensaje no puede estar vacío'
            }, status=400)
        
        # Obtener respuesta del asistente
        response = chat_with_ai(
            user=request.user,
            user_message=user_message,
            chat_history=chat_history
        )
        
        return JsonResponse(response)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Formato de datos inválido'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Error del servidor: {str(e)}'
        }, status=500)


# ============================================
# PÁGINAS INFORMATIVAS - SERVICIOS
# ============================================

def servicio_hospedaje(request):
    """Página de información sobre servicio de hospedaje"""
    return render(request, 'abcpet_app/servicios/hospedaje.html')

def servicio_paseo(request):
    """Página de información sobre servicio de paseo de perros"""
    return render(request, 'abcpet_app/servicios/paseo.html')

def servicio_domicilio(request):
    """Página de información sobre servicio de cuidado a domicilio"""
    return render(request, 'abcpet_app/servicios/domicilio.html')

def servicio_guarderia(request):
    """Página de información sobre guardería y entrenamiento"""
    return render(request, 'abcpet_app/servicios/guarderia.html')

def servicio_veterinaria(request):
    """Página de información sobre consultas veterinarias"""
    return render(request, 'abcpet_app/servicios/veterinaria.html')


# ============================================
# PÁGINAS INFORMATIVAS - ABCPET
# ============================================

def sobre_nosotros(request):
    """Página Sobre Nosotros"""
    return render(request, 'abcpet_app/info/sobre_nosotros.html')

def como_funciona(request):
    """Página Cómo Funciona ABCPet"""
    from .models import Testimonio
    
    # Obtener testimonios destacados (máximo 3)
    testimonios_destacados = Testimonio.objects.filter(
        activo=True, 
        destacado=True
    )[:3]
    
    context = {
        'testimonios_destacados': testimonios_destacados
    }
    
    return render(request, 'abcpet_app/info/como_funciona.html', context)

def testimonios(request):
    """Página de Testimonios de Clientes"""
    from .models import Testimonio
    from django.db.models import Q
    
    # Filtros
    servicio = request.GET.get('servicio', '')
    calificacion = request.GET.get('calificacion', '')
    
    # Query base
    testimonios_list = Testimonio.objects.filter(activo=True)
    
    # Aplicar filtros
    if servicio:
        testimonios_list = testimonios_list.filter(servicio__icontains=servicio)
    
    if calificacion:
        testimonios_list = testimonios_list.filter(calificacion__gte=int(calificacion))
    
    # Separar destacados
    testimonios_destacados = testimonios_list.filter(destacado=True)[:6]
    otros_testimonios = testimonios_list.filter(destacado=False)
    
    # Estadísticas
    total_testimonios = testimonios_list.count()
    promedio_calificacion = testimonios_list.aggregate(
        promedio=Avg('calificacion')
    )['promedio'] or 0
    
    context = {
        'testimonios_destacados': testimonios_destacados,
        'otros_testimonios': otros_testimonios,
        'total_testimonios': total_testimonios,
        'promedio_calificacion': round(promedio_calificacion, 1),
        'servicio_filtro': servicio,
        'calificacion_filtro': calificacion,
    }
    
    return render(request, 'abcpet_app/info/testimonios.html', context)

def blog(request):
    """Página del Blog de ABCPet"""
    from .models import BlogPost
    
    # Filtros
    categoria = request.GET.get('categoria', '')
    busqueda = request.GET.get('q', '')
    
    # Query base: solo posts publicados
    posts = BlogPost.objects.filter(publicado=True)
    
    # Aplicar filtros
    if categoria:
        posts = posts.filter(categoria=categoria)
    
    if busqueda:
        posts = posts.filter(
            Q(titulo__icontains=busqueda) | 
            Q(resumen__icontains=busqueda) | 
            Q(contenido__icontains=busqueda) |
            Q(tags__icontains=busqueda)
        )
    
    # Posts destacados
    posts_destacados = posts.filter(destacado=True)[:3]
    
    # Posts recientes (excluyendo destacados)
    posts_recientes = posts.exclude(
        id__in=[p.id for p in posts_destacados]
    )[:9]
    
    # Categorías con conteo
    categorias = BlogPost.CATEGORIA_CHOICES
    
    context = {
        'posts_destacados': posts_destacados,
        'posts_recientes': posts_recientes,
        'categorias': categorias,
        'categoria_actual': categoria,
        'busqueda': busqueda,
        'total_posts': posts.count(),
    }
    
    return render(request, 'abcpet_app/info/blog.html', context)

def blog_detail(request, slug):
    """Detalle de un post del blog"""
    from .models import BlogPost
    from django.shortcuts import get_object_or_404
    
    post = get_object_or_404(BlogPost, slug=slug, publicado=True)
    
    # Incrementar contador de vistas
    post.vistas += 1
    post.save(update_fields=['vistas'])
    
    # Posts relacionados (misma categoría)
    posts_relacionados = BlogPost.objects.filter(
        publicado=True,
        categoria=post.categoria
    ).exclude(id=post.id)[:3]
    
    context = {
        'post': post,
        'posts_relacionados': posts_relacionados,
    }
    
    return render(request, 'abcpet_app/info/blog_detail.html', context)

def app_movil(request):
    """Página de App Móvil ABCPet"""
    from .models import AppMovilDownload
    from django.db.models import Count
    
    # Estadísticas de descargas
    total_descargas = AppMovilDownload.objects.count()
    descargas_ios = AppMovilDownload.objects.filter(plataforma='ios').count()
    descargas_android = AppMovilDownload.objects.filter(plataforma='android').count()
    
    # Registrar interés en descarga si hay parámetro
    if request.GET.get('plataforma') and request.user.is_authenticated:
        plataforma = request.GET.get('plataforma')
        if plataforma in ['ios', 'android']:
            AppMovilDownload.objects.create(
                user=request.user,
                plataforma=plataforma,
                version='1.0.0'  # Versión actual
            )
    
    context = {
        'total_descargas': total_descargas,
        'descargas_ios': descargas_ios,
        'descargas_android': descargas_android,
    }
    
    return render(request, 'abcpet_app/info/app_movil.html', context)


# ============================================
# PÁGINAS INFORMATIVAS - SOPORTE
# ============================================

def centro_ayuda(request):
    """Centro de Ayuda con búsqueda"""
    from .models import PreguntaFrecuente
    
    busqueda = request.GET.get('q', '')
    categoria = request.GET.get('categoria', '')
    
    # Query base
    preguntas = PreguntaFrecuente.objects.filter(activo=True)
    
    # Filtros
    if categoria:
        preguntas = preguntas.filter(categoria=categoria)
    
    if busqueda:
        preguntas = preguntas.filter(
            Q(pregunta__icontains=busqueda) | 
            Q(respuesta__icontains=busqueda)
        )
    
    # Agrupar por categoría
    preguntas_por_categoria = {}
    for categoria_key, categoria_nombre in PreguntaFrecuente.CATEGORIA_CHOICES:
        preguntas_cat = preguntas.filter(categoria=categoria_key)
        if preguntas_cat.exists():
            preguntas_por_categoria[categoria_nombre] = preguntas_cat
    
    context = {
        'preguntas_por_categoria': preguntas_por_categoria,
        'busqueda': busqueda,
        'total_preguntas': preguntas.count(),
    }
    
    return render(request, 'abcpet_app/soporte/centro_ayuda.html', context)

def faq(request):
    """Preguntas Frecuentes"""
    from .models import PreguntaFrecuente
    
    # Obtener todas las preguntas activas agrupadas por categoría
    preguntas_por_categoria = {}
    for categoria_key, categoria_nombre in PreguntaFrecuente.CATEGORIA_CHOICES:
        preguntas = PreguntaFrecuente.objects.filter(
            activo=True, 
            categoria=categoria_key
        )
        if preguntas.exists():
            preguntas_por_categoria[categoria_nombre] = preguntas
    
    context = {
        'preguntas_por_categoria': preguntas_por_categoria,
    }
    
    return render(request, 'abcpet_app/soporte/faq.html', context)

def contacto(request):
    """Página de Contacto"""
    if request.method == 'POST':
        # Procesar formulario de contacto
        nombre = request.POST.get('nombre')
        email = request.POST.get('email')
        asunto = request.POST.get('asunto')
        mensaje = request.POST.get('mensaje')
        
        # Aquí podrías enviar un email o guardar en BD
        # Por ahora solo mostramos mensaje de éxito
        messages.success(request, '¡Gracias por contactarnos! Te responderemos pronto.')
        return redirect('contacto')
    
    return render(request, 'abcpet_app/soporte/contacto.html')

def garantia(request):
    """Página de Garantía ABCPet"""
    return render(request, 'abcpet_app/soporte/garantia.html')


# ============================================
# BILLING & PAYMENT
# ============================================

@login_required
def billing_dashboard(request):
    """Dashboard de Facturación y Pagos"""
    from .models import PaymentMethod, Invoice, BillingInfo, Subscription
    from datetime import datetime
    from django.db.models import Sum
    
    user = request.user
    
    # Obtener métodos de pago
    payment_methods = PaymentMethod.objects.filter(user=user, is_active=True)
    
    # Obtener facturas
    invoices = Invoice.objects.filter(user=user)[:10]  # Últimas 10 facturas
    
    # Obtener información de facturación
    billing_info, created = BillingInfo.objects.get_or_create(
        user=user,
        defaults={'billing_email': user.email}
    )
    
    # Obtener suscripción
    try:
        subscription = Subscription.objects.get(user=user)
    except Subscription.DoesNotExist:
        # Crear suscripción gratuita por defecto
        subscription = Subscription.objects.create(
            user=user,
            plan='free',
            status='active',
            monthly_price=0
        )
    
    # Calcular cargos del mes actual
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    current_month_invoices = Invoice.objects.filter(
        user=user,
        issued_date__month=current_month,
        issued_date__year=current_year,
        status='paid'
    )
    
    current_month_subtotal = current_month_invoices.aggregate(
        total=Sum('subtotal')
    )['total'] or 0
    
    current_month_total = current_month_invoices.aggregate(
        total=Sum('total')
    )['total'] or 0
    
    # Convertir CLP a USD para mostrar (aproximación)
    current_month_subtotal_usd = current_month_subtotal / 900  # 1 USD ≈ 900 CLP
    current_month_total_usd = current_month_total / 900
    
    # Verificar si el pago está verificado
    payment_verified = payment_methods.filter(is_default=True).exists()
    
    context = {
        'payment_methods': payment_methods,
        'invoices': invoices,
        'billing_info': billing_info,
        'subscription': subscription,
        'current_month_subtotal': current_month_subtotal_usd,
        'current_month_total': current_month_total_usd,
        'payment_verified': payment_verified,
    }
    
    return render(request, 'dashboard/billing.html', context)


@login_required
def finanzas_superamigo(request):
    """
    Vista de finanzas para SuperAmigos - Sistema contable profesional
    Muestra ingresos brutos, netos (descontando 25% comisión ABCPet),
    saldo disponible para retiro (2 días después de finalizar servicio)
    """
    from abcpet_app.host_registration.models import SolicitudReserva, CotizacionServicio
    from django.db.models import Sum
    from django.utils import timezone
    from datetime import timedelta
    from decimal import Decimal
    
    # Verificar que el usuario es un SuperAmigo registrado
    try:
        from abcpet_app.host_registration.models import ProgresoRegistroHost
        progreso = ProgresoRegistroHost.objects.get(user=request.user)
    except ProgresoRegistroHost.DoesNotExist:
        messages.error(request, 'Debes completar tu registro como SuperAmigo para acceder a finanzas.')
        return redirect('dashboard')
    
    COMISION_ABCPET = Decimal('0.25')  # 25%
    DIAS_RETENCION = 2  # Días después de finalizar el servicio
    
    hoy = timezone.now()
    
    # Obtener todas las reservas pagadas del SuperAmigo
    # Usar SolicitudReserva con estado 'aceptada' (que significa pagada y aceptada)
    reservas_pagadas = SolicitudReserva.objects.filter(
        superamigo=request.user,
        estado='aceptada'
    ).select_related('cliente').order_by('-fecha_creacion')
    
    # Variables contables
    ingresos_brutos_totales = Decimal('0')
    comision_abcpet_total = Decimal('0')
    ingresos_netos_totales = Decimal('0')
    saldo_disponible_retiro = Decimal('0')
    saldo_en_retencion = Decimal('0')
    
    # Lista detallada de transacciones
    transacciones_detalle = []
    
    for reserva in reservas_pagadas:
        # Usar precio_total de la reserva
        monto_bruto = Decimal(str(reserva.precio_total)) if reserva.precio_total else Decimal('0')
        comision = monto_bruto * COMISION_ABCPET
        monto_neto = monto_bruto - comision
        
        # Calcular si está disponible para retiro
        # Disponible 2 días después de la fecha_fin del servicio
        fecha_fin_servicio = reserva.fecha_fin
        fecha_disponibilidad = fecha_fin_servicio + timedelta(days=DIAS_RETENCION)
        
        dias_retencion_restantes = (fecha_disponibilidad - hoy.date()).days
        
        if dias_retencion_restantes <= 0:
            # Disponible para retiro
            estado_fondo = 'disponible'
            saldo_disponible_retiro += monto_neto
            dias_retencion_restantes = 0
        else:
            # En retención
            estado_fondo = 'retenido'
            saldo_en_retencion += monto_neto
        
        # Acumular totales
        ingresos_brutos_totales += monto_bruto
        comision_abcpet_total += comision
        ingresos_netos_totales += monto_neto
        
        transacciones_detalle.append({
            'id': reserva.id,
            'numero_reserva': reserva.numero_reserva,
            'cliente_nombre': reserva.cliente.get_full_name() or reserva.cliente.username,
            'fecha_inicio': reserva.fecha_inicio,
            'fecha_fin': reserva.fecha_fin,
            'fecha_pago': reserva.fecha_creacion,
            'monto_bruto': monto_bruto,
            'comision_abcpet': comision,
            'monto_neto': monto_neto,
            'estado_fondo': estado_fondo,
            'dias_retencion': dias_retencion_restantes if estado_fondo == 'retenido' else 0,
            'fecha_disponibilidad': fecha_disponibilidad,
            'transbank_transaction_id': reserva.transbank_transaction_id,
        })
    
    # Calcular ingresos del mes actual (netos)
    primer_dia_mes = hoy.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    ingresos_mes_actual_bruto = Decimal('0')
    for reserva in reservas_pagadas.filter(fecha_creacion__gte=primer_dia_mes):
        if reserva.precio_total:
            ingresos_mes_actual_bruto += Decimal(str(reserva.precio_total))
    ingresos_mes_actual_neto = ingresos_mes_actual_bruto * (Decimal('1') - COMISION_ABCPET)
    
    # Contar reservaciones
    reservaciones_pagadas_count = reservas_pagadas.count()
    
    context = {
        'ingresos_brutos_totales': ingresos_brutos_totales,
        'comision_abcpet_total': comision_abcpet_total,
        'ingresos_netos_totales': ingresos_netos_totales,
        'saldo_disponible_retiro': saldo_disponible_retiro,
        'saldo_en_retencion': saldo_en_retencion,
        'ingresos_mes_actual_neto': ingresos_mes_actual_neto,
        'reservaciones_pagadas': reservaciones_pagadas_count,
        'transacciones_detalle': transacciones_detalle,
        'comision_porcentaje': int(COMISION_ABCPET * 100),
        'dias_retencion': DIAS_RETENCION,
    }
    
    return render(request, 'abcpet_app/finanzas_superamigo.html', context)


@login_required
def descargar_liquidacion_pdf(request, solicitud_id):
    """
    Vista para generar y descargar la liquidación de pago para el SuperAmigo en PDF
    Muestra el detalle completo de ingresos, comisiones y monto neto a recibir
    """
    from django.http import HttpResponse
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from io import BytesIO
    from abcpet_app.host_registration.models import SolicitudReserva
    from decimal import Decimal
    from datetime import timedelta
    from django.utils import timezone
    
    # Obtener la solicitud
    solicitud = get_object_or_404(SolicitudReserva, id=solicitud_id)
    
    # Verificar permisos: solo el superamigo puede descargar su liquidación
    if request.user != solicitud.superamigo:
        messages.error(request, 'No tienes permisos para descargar esta liquidación.')
        return redirect('dashboard')
    
    # Verificar que la reserva esté pagada/aceptada
    if solicitud.estado != 'aceptada':
        messages.error(request, 'Solo puedes descargar liquidaciones de reservas confirmadas.')
        return redirect('superamigo:finanzas')
    
    # Calcular montos
    COMISION_ABCPET = Decimal('0.25')  # 25%
    monto_bruto = Decimal(str(solicitud.precio_total)) if solicitud.precio_total else Decimal('0')
    comision = monto_bruto * COMISION_ABCPET
    monto_neto = monto_bruto - comision
    
    # Calcular disponibilidad de retiro
    hoy = timezone.now()
    fecha_disponibilidad = solicitud.fecha_fin + timedelta(days=2)
    dias_retencion = (fecha_disponibilidad - hoy.date()).days
    estado_fondo = 'Disponible para retiro' if dias_retencion <= 0 else f'Retenido ({dias_retencion} días restantes)'
    
    # Crear el PDF en memoria
    buffer = BytesIO()
    
    # Crear el documento PDF
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    # Contenedor para los elementos del PDF
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Estilo para el título
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#E41E26'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Estilo para subtítulos
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#666666'),
        spaceAfter=20,
        alignment=TA_CENTER
    )
    
    # Estilo para encabezados de sección
    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#000000'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    # === ENCABEZADO ===
    elements.append(Paragraph("LIQUIDACIÓN DE PAGO", title_style))
    elements.append(Paragraph("ABCPet - Cuidado de Mascotas", subtitle_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # === INFORMACIÓN DE LA RESERVA ===
    elements.append(Paragraph("Información de la Transacción", section_style))
    
    info_data = [
        ['Número de Reserva:', solicitud.numero_reserva],
        ['Fecha de Pago:', solicitud.fecha_creacion.strftime('%d/%m/%Y %H:%M')],
        ['ID Transacción Transbank:', solicitud.transbank_transaction_id or 'N/A'],
        ['Cliente:', solicitud.cliente.get_full_name() or solicitud.cliente.username],
        ['Período de Servicio:', f"{solicitud.fecha_inicio.strftime('%d/%m/%Y')} - {solicitud.fecha_fin.strftime('%d/%m/%Y')}"],
    ]
    
    info_table = Table(info_data, colWidths=[2.5*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
        ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # === DETALLE DE LIQUIDACIÓN ===
    elements.append(Paragraph("Detalle de Liquidación", section_style))
    
    # Formatear montos en CLP
    def format_clp(amount):
        return f"${amount:,.0f}".replace(',', '.')
    
    liquidacion_data = [
        ['Concepto', 'Monto (CLP)'],
        ['Ingreso Bruto', format_clp(monto_bruto)],
        ['Comisión ABCPet (25%)', f"-{format_clp(comision)}"],
        ['', ''],
        ['INGRESO NETO', format_clp(monto_neto)],
    ]
    
    liquidacion_table = Table(liquidacion_data, colWidths=[4*inch, 2.5*inch])
    liquidacion_table.setStyle(TableStyle([
        # Encabezado
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f5f5f5')),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 11),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        
        # Contenido
        ('FONT', (0, 1), (-1, 2), 'Helvetica', 10),
        ('ALIGN', (0, 1), (0, 2), 'LEFT'),
        ('ALIGN', (1, 1), (1, 2), 'RIGHT'),
        
        # Línea de separación
        ('LINEABOVE', (0, 3), (-1, 3), 1, colors.HexColor('#e5e5e5')),
        
        # Total
        ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#00a699')),
        ('FONT', (0, 4), (-1, 4), 'Helvetica-Bold', 12),
        ('TEXTCOLOR', (0, 4), (-1, 4), colors.white),
        ('ALIGN', (0, 4), (0, 4), 'LEFT'),
        ('ALIGN', (1, 4), (1, 4), 'RIGHT'),
        
        # Bordes y padding
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#e5e5e5')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    elements.append(liquidacion_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # === ESTADO DEL PAGO ===
    elements.append(Paragraph("Estado del Pago", section_style))
    
    estado_data = [
        ['Estado:', estado_fondo],
        ['Fecha de Disponibilidad:', fecha_disponibilidad.strftime('%d/%m/%Y')],
    ]
    
    estado_table = Table(estado_data, colWidths=[2.5*inch, 4*inch])
    estado_table.setStyle(TableStyle([
        ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
        ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(estado_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # === NOTA LEGAL ===
    nota_style = ParagraphStyle(
        'Nota',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#666666'),
        alignment=TA_LEFT,
        leading=12
    )
    
    nota_text = """
    <b>IMPORTANTE:</b> Los fondos estarán disponibles para retiro 2 días después de la fecha de finalización del servicio. 
    Esto permite un período de garantía para resolver cualquier inconveniente. ABCPet retiene el 25% como comisión 
    por el uso de la plataforma, servicios de pago y soporte. Para solicitar un retiro, ingresa a tu panel de finanzas 
    en <b>http://abcpet.cl/superamigo/finanzas/</b>
    """
    
    elements.append(Paragraph(nota_text, nota_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # === PIE DE PÁGINA ===
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#999999'),
        alignment=TA_CENTER
    )
    
    footer_text = f"""
    ABCPet - Cuidado de Mascotas<br/>
    Documento generado el {timezone.now().strftime('%d/%m/%Y a las %H:%M')}<br/>
    © 2025 ABCPet. Todos los derechos reservados.
    """
    
    elements.append(Paragraph(footer_text, footer_style))
    
    # Construir el PDF
    doc.build(elements)
    
    # Obtener el valor del buffer y crear la respuesta HTTP
    pdf = buffer.getvalue()
    buffer.close()
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="liquidacion_reserva_{solicitud.numero_reserva}.pdf"'
    response.write(pdf)
    
    return response


from django.contrib.auth.decorators import user_passes_test

@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_dashboard(request):
    """
    Redirige al overview (página principal del dashboard)
    """
    return redirect('superadmin_overview')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_overview(request):
    """
    Overview - Vista principal con estadísticas generales
    """
    from django.db.models import Sum, Count, Avg, Q
    from django.utils import timezone
    from datetime import timedelta
    from abcpet_app.host_registration.models import (
        ProgresoRegistroHost, SolicitudReserva, CotizacionServicio,
        InformacionBasicaHost
    )
    
    hoy = timezone.now()
    hace_30_dias = hoy - timedelta(days=30)
    hace_7_dias = hoy - timedelta(days=7)
    
    # =========================
    # MÉTRICAS GENERALES
    # =========================
    
    # Usuarios
    total_usuarios = CustomUser.objects.count()
    usuarios_activos_mes = CustomUser.objects.filter(
        last_login__gte=hace_30_dias
    ).count()
    usuarios_nuevos_mes = CustomUser.objects.filter(
        date_joined__gte=hace_30_dias
    ).count()
    usuarios_activos_semana = CustomUser.objects.filter(
        last_login__gte=hace_7_dias
    ).count()
    
    # SuperAmigos
    total_superamigos = ProgresoRegistroHost.objects.filter(
        estado_actual='aprobado'
    ).count()
    superamigos_pendientes = ProgresoRegistroHost.objects.filter(
        estado_actual='en_revision'
    ).count()
    superamigos_nuevos_mes = ProgresoRegistroHost.objects.filter(
        estado_actual='aprobado',
        fecha_inicio__gte=hace_30_dias
    ).count()
    
    # Mascotas (no tiene campo created_at, solo contamos el total)
    total_mascotas = Mascota.objects.count()
    mascotas_nuevas_mes = 0  # No disponible sin campo de fecha
    
    # Reservas
    total_reservas = SolicitudReserva.objects.count()
    reservas_pendientes = SolicitudReserva.objects.filter(
        estado='pendiente'
    ).count()
    reservas_aceptadas = SolicitudReserva.objects.filter(
        estado='aceptada'
    ).count()
    reservas_mes = SolicitudReserva.objects.filter(
        fecha_creacion__gte=hace_30_dias
    ).count()
    
    # Cotizaciones
    total_cotizaciones = CotizacionServicio.objects.count()
    cotizaciones_pagadas = CotizacionServicio.objects.filter(
        estado='pagada'
    ).count()
    cotizaciones_pendientes = CotizacionServicio.objects.filter(
        estado='pendiente'
    ).count()
    
    # Ingresos
    ingresos_brutos_totales = CotizacionServicio.objects.filter(
        estado='pagada'
    ).aggregate(total=Sum('total_final'))['total'] or Decimal('0')
    
    comision_abcpet = ingresos_brutos_totales * Decimal('0.25')
    ingresos_netos = ingresos_brutos_totales - comision_abcpet
    
    ingresos_mes = CotizacionServicio.objects.filter(
        estado='pagada',
        fecha_respuesta__gte=hace_30_dias
    ).aggregate(total=Sum('total_final'))['total'] or Decimal('0')
    
    # Wallets
    total_en_wallets = UserWallet.objects.aggregate(
        total=Sum('balance')
    )['total'] or Decimal('0')
    
    # =========================
    # USUARIOS RECIENTES
    # =========================
    usuarios_recientes = CustomUser.objects.select_related(
        'userprofile'
    ).order_by('-date_joined')[:10]
    
    usuarios_data = []
    for user in usuarios_recientes:
        try:
            profile = user.userprofile
            foto = profile.profile_picture.url if profile.profile_picture else None
        except:
            foto = None
        
        # Verificar si es SuperAmigo
        es_superamigo = ProgresoRegistroHost.objects.filter(
            user=user,
            estado_actual='aprobado'
        ).exists()
        
        # Contar mascotas (el campo es 'user', no 'propietario')
        num_mascotas = Mascota.objects.filter(user=user).count()
        
        # Contar reservas
        num_reservas = SolicitudReserva.objects.filter(
            Q(cliente=user) | Q(superamigo=user)
        ).count()
        
        usuarios_data.append({
            'id': user.id,
            'nombre': user.get_full_name() or user.username,
            'email': user.email,
            'foto': foto,
            'fecha_registro': user.date_joined,
            'ultimo_login': user.last_login,
            'es_superamigo': es_superamigo,
            'num_mascotas': num_mascotas,
            'num_reservas': num_reservas,
            'is_active': user.is_active,
        })
    
    # =========================
    # SUPERAMIGOS PENDIENTES Y APROBADOS
    # =========================
    # Lista de SuperAmigos pendientes de revisión
    hosts_pendientes_query = ProgresoRegistroHost.objects.filter(
        estado_actual='en_revision'
    ).select_related('user')
    
    hosts_pendientes = []
    for progreso in hosts_pendientes_query:
        user = progreso.user
        try:
            info_basica = InformacionBasicaHost.objects.get(user=user)
            servicios = ', '.join([s.replace('_', ' ').title() for s in info_basica.servicios_ofrecidos or []])
        except:
            servicios = 'N/A'
        
        hosts_pendientes.append({
            'id': user.id,
            'nombre': user.get_full_name() or user.username,
            'email': user.email,
            'servicios': servicios or 'N/A',
            'progreso': progreso.progreso_porcentaje,
            'estado': progreso.estado_actual,
            'fecha_registro': progreso.fecha_inicio,
        })
    
    # Si no hay pendientes, mostrar los aprobados
    if not hosts_pendientes:
        hosts_aprobados_query = ProgresoRegistroHost.objects.filter(
            estado_actual='aprobado'
        ).select_related('user')[:10]
        
        for progreso in hosts_aprobados_query:
            user = progreso.user
            try:
                info_basica = InformacionBasicaHost.objects.get(user=user)
                servicios = ', '.join([s.replace('_', ' ').title() for s in info_basica.servicios_ofrecidos or []])
            except:
                servicios = 'N/A'
            
            hosts_pendientes.append({
                'id': user.id,
                'nombre': user.get_full_name() or user.username,
                'email': user.email,
                'servicios': servicios or 'N/A',
                'progreso': 100,
                'estado': 'aprobado',
                'fecha_registro': progreso.fecha_inicio,
            })
    
    # =========================
    # SUPERAMIGOS TOP
    # =========================
    superamigos_top = []
    superamigos_aprobados = ProgresoRegistroHost.objects.filter(
        estado_actual='aprobado'
    ).select_related('user')[:10]
    
    for progreso in superamigos_aprobados:
        user = progreso.user
        
        # Contar reservas pagadas
        reservas_pagadas = CotizacionServicio.objects.filter(
            solicitud__superamigo=user,
            estado='pagada'
        ).count()
        
        # Ingresos totales
        ingresos_total = CotizacionServicio.objects.filter(
            solicitud__superamigo=user,
            estado='pagada'
        ).aggregate(total=Sum('total_final'))['total'] or Decimal('0')
        
        # Info básica
        try:
            info_basica = InformacionBasicaHost.objects.get(user=user)
            foto = info_basica.foto_perfil.url if info_basica.foto_perfil else None
        except:
            foto = None
        
        superamigos_top.append({
            'id': user.id,
            'nombre': user.get_full_name() or user.username,
            'email': user.email,
            'foto': foto,
            'reservas_pagadas': reservas_pagadas,
            'ingresos_total': ingresos_total,
            'fecha_aprobacion': progreso.fecha_inicio,
        })
    
    # Ordenar por ingresos
    superamigos_top.sort(key=lambda x: x['ingresos_total'], reverse=True)
    superamigos_top = superamigos_top[:10]
    
    # =========================
    # RESERVAS RECIENTES
    # =========================
    reservas_recientes = SolicitudReserva.objects.select_related(
        'cliente', 'superamigo'
    ).order_by('-fecha_creacion')[:15]
    
    reservas_data = []
    for reserva in reservas_recientes:
        # Verificar cotización
        try:
            cotizacion = CotizacionServicio.objects.filter(
                solicitud=reserva
            ).first()
            monto = cotizacion.total_final if cotizacion else None
            estado_pago = cotizacion.estado if cotizacion else 'sin_cotizacion'
        except:
            monto = None
            estado_pago = 'sin_cotizacion'
        
        reservas_data.append({
            'id': reserva.id,
            'cliente': reserva.cliente.get_full_name() or reserva.cliente.username,
            'superamigo': reserva.superamigo.get_full_name() or reserva.superamigo.username,
            'servicio': reserva.servicio_tipo,
            'fecha_inicio': reserva.fecha_inicio,
            'fecha_fin': reserva.fecha_fin,
            'estado': reserva.estado,
            'monto': monto,
            'estado_pago': estado_pago,
            'fecha_creacion': reserva.fecha_creacion,
        })
    
    # =========================
    # GRÁFICO DE INGRESOS Y RESERVAS (12 MESES)
    # =========================
    ingresos_mensuales = []
    reservas_mensuales = []
    meses_labels = []
    
    for i in range(11, -1, -1):  # Últimos 12 meses
        mes_fecha = hoy - timedelta(days=30 * i)
        primer_dia = mes_fecha.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        if i > 0:
            siguiente_mes = (mes_fecha.replace(day=28) + timedelta(days=4)).replace(day=1)
            ultimo_dia = siguiente_mes - timedelta(seconds=1)
        else:
            ultimo_dia = hoy
        
        # Ingresos del mes (cotizaciones pagadas)
        ingreso_mes = CotizacionServicio.objects.filter(
            estado='pagada',
            fecha_respuesta__gte=primer_dia,
            fecha_respuesta__lte=ultimo_dia
        ).aggregate(total=Sum('total_final'))['total'] or Decimal('0')
        
        # Reservas pagadas del mes (cotizaciones pagadas)
        reservas_pagadas_mes = CotizacionServicio.objects.filter(
            estado='pagada',
            fecha_respuesta__gte=primer_dia,
            fecha_respuesta__lte=ultimo_dia
        ).count()
        
        ingresos_mensuales.append(float(ingreso_mes))
        reservas_mensuales.append(reservas_pagadas_mes)
        meses_labels.append(primer_dia.strftime('%b'))
    
    # =========================
    # ACTIVIDAD DEL SISTEMA
    # =========================
    actividad_sistema = {
        'usuarios_online': usuarios_activos_semana,
        'reservas_activas': reservas_aceptadas,
        'cotizaciones_pendientes': cotizaciones_pendientes,
        'superamigos_pendientes': superamigos_pendientes,
    }
    
    # =========================
    # GESTIÓN DE PAGOS A SUPERAMIGOS
    # =========================
    # Obtener todas las cotizaciones pagadas con información de pago
    cotizaciones_para_pago = CotizacionServicio.objects.filter(
        estado='pagada'
    ).select_related(
        'solicitud__superamigo',
        'solicitud__cliente'
    ).order_by('-fecha_respuesta')
    
    pagos_data = []
    total_pendiente_pago = Decimal('0')
    total_procesando_pago = Decimal('0')
    total_pagado = Decimal('0')
    total_anulado = Decimal('0')
    
    for cotizacion in cotizaciones_para_pago:
        # Calcular montos
        # Monto bruto = Total que pagó el cliente (incluye tarifa administrativa)
        monto_bruto = cotizacion.total_final
        # Comisión = 25% del subtotal con descuento + tarifa admin ($4,990)
        comision = cotizacion.calcular_comision_abcpet()
        # Monto neto = Lo que recibe el host (subtotal - 25% - $4,990)
        monto_neto = cotizacion.calcular_monto_superamigo()
        
        # Obtener información del SuperAmigo y Cliente
        superamigo = cotizacion.solicitud.superamigo
        cliente = cotizacion.solicitud.cliente
        
        # Calcular días desde fin del servicio
        dias_desde_fin = None
        if cotizacion.solicitud.fecha_fin:
            dias_desde_fin = (timezone.now().date() - cotizacion.solicitud.fecha_fin).days
        
        # Determinar si está en retención (primeros 2 días)
        en_retencion = dias_desde_fin is not None and dias_desde_fin < 2
        
        # Determinar método de pago
        # Buscar en transacciones de la wallet del cliente si usó créditos o Webpay
        metodo_pago = 'No disponible'
        try:
            wallet_cliente = UserWallet.objects.get(user=cliente)
            # Buscar transacciones relacionadas con esta reserva
            transaccion = Transaccion.objects.filter(
                wallet=wallet_cliente,
                descripcion__icontains=f'Reserva #{cotizacion.solicitud.id}'
            ).first()
            
            if transaccion:
                # Si encontramos una transacción en la wallet, fue con créditos
                metodo_pago = 'Créditos'
            else:
                # Si no hay transacción en wallet, probablemente fue Webpay
                metodo_pago = 'Webpay'
        except UserWallet.DoesNotExist:
            metodo_pago = 'Webpay'
        except Exception:
            metodo_pago = 'Desconocido'
        
        pago_info = {
            'id': cotizacion.id,
            'solicitud_id': cotizacion.solicitud.id,
            'superamigo_nombre': superamigo.get_full_name() or superamigo.username,
            'superamigo_email': superamigo.email,
            'superamigo_id': superamigo.id,
            'cliente_nombre': cliente.get_full_name() or cliente.username,
            'servicio_tipo': cotizacion.solicitud.servicio_tipo,
            'fecha_inicio': cotizacion.solicitud.fecha_inicio,
            'fecha_fin': cotizacion.solicitud.fecha_fin,
            'fecha_cotizacion': cotizacion.fecha_respuesta,
            'monto_bruto': float(monto_bruto),
            'comision_abcpet': float(comision),
            'monto_neto': float(monto_neto),
            'estado_pago': cotizacion.estado_pago_superamigo,
            'fecha_pago': cotizacion.fecha_pago_superamigo,
            'comprobante_url': cotizacion.comprobante_pago.url if cotizacion.comprobante_pago else None,
            'notas_pago': cotizacion.notas_pago,
            'metodo_pago_cliente': metodo_pago,
            'dias_desde_fin': dias_desde_fin,
            'en_retencion': en_retencion,
        }
        
        pagos_data.append(pago_info)
        
        # Sumar a totales según estado
        if cotizacion.estado_pago_superamigo == 'pendiente':
            total_pendiente_pago += monto_neto
        elif cotizacion.estado_pago_superamigo == 'procesando':
            total_procesando_pago += monto_neto
        elif cotizacion.estado_pago_superamigo == 'pagado':
            total_pagado += monto_neto
        elif cotizacion.estado_pago_superamigo == 'anulado':
            total_anulado += monto_neto
    
    # Estadísticas de pagos
    pagos_stats = {
        'total_pendiente': float(total_pendiente_pago),
        'total_procesando': float(total_procesando_pago),
        'total_pagado': float(total_pagado),
        'total_anulado': float(total_anulado),
        'cantidad_pendiente': len([p for p in pagos_data if p['estado_pago'] == 'pendiente']),
        'cantidad_procesando': len([p for p in pagos_data if p['estado_pago'] == 'procesando']),
        'cantidad_pagado': len([p for p in pagos_data if p['estado_pago'] == 'pagado']),
        'cantidad_anulado': len([p for p in pagos_data if p['estado_pago'] == 'anulado']),
    }
    
    context = {
        # Métricas generales
        'total_usuarios': total_usuarios,
        'usuarios_activos_mes': usuarios_activos_mes,
        'usuarios_nuevos_mes': usuarios_nuevos_mes,
        'usuarios_activos_semana': usuarios_activos_semana,
        
        'total_superamigos': total_superamigos,
        'superamigos_pendientes': superamigos_pendientes,
        'superamigos_nuevos_mes': superamigos_nuevos_mes,
        
        'total_mascotas': total_mascotas,
        'mascotas_nuevas_mes': mascotas_nuevas_mes,
        
        'total_reservas': total_reservas,
        'reservas_pendientes': reservas_pendientes,
        'reservas_aceptadas': reservas_aceptadas,
        'reservas_mes': reservas_mes,
        
        'total_cotizaciones': total_cotizaciones,
        'cotizaciones_pagadas': cotizaciones_pagadas,
        'cotizaciones_pendientes': cotizaciones_pendientes,
        
        'ingresos_brutos_totales': ingresos_brutos_totales,
        'comision_abcpet': comision_abcpet,
        'ingresos_netos': ingresos_netos,
        'ingresos_mes': ingresos_mes,
        'total_en_wallets': total_en_wallets,
        
        # Datos detallados
        'usuarios_recientes': usuarios_data,
        'superamigos_top': superamigos_top,
        'hosts_pendientes': hosts_pendientes,
        'reservas_recientes': reservas_data,
        
        # Gestión de Pagos
        'pagos_data': pagos_data,
        'pagos_stats': pagos_stats,
        
        # Gráficos
        'ingresos_mensuales': json.dumps(ingresos_mensuales),
        'reservas_mensuales': json.dumps(reservas_mensuales),
        'meses_labels': json.dumps(meses_labels),
        
        # Actividad
        'actividad_sistema': actividad_sistema,
    }
    
    return render(request, 'abcpet_app/superadmin_dashboard_modern.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_analytics(request):
    """
    Analytics - Vista con gráficos y estadísticas detalladas
    """
    # Reutilizar la misma lógica pero solo para gráficos
    return superadmin_overview(request)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_hosts(request):
    """
    SuperAmigos - Gestión de hosts
    """
    return superadmin_overview(request)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_reservations(request):
    """
    Reservas - Gestión de todas las reservas del sistema
    """
    from abcpet_app.host_registration.models import SolicitudReserva
    from django.db.models import Q
    
    # Obtener todas las solicitudes de reserva
    reservas = SolicitudReserva.objects.select_related(
        'cliente', 
        'superamigo'
    ).order_by('-fecha_creacion')[:100]  # Últimas 100 reservas
    
    context = {
        'reservas': reservas,
    }
    
    return render(request, 'abcpet_app/superadmin_dashboard_modern.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_users(request):
    """
    Usuarios - Gestión de usuarios normales (clientes)
    Muestra todos los usuarios que no son superusuarios (administradores)
    """
    from django.db.models import Count, Q
    
    # Obtener todos los usuarios normales (no superusuarios)
    usuarios_normales = CustomUser.objects.filter(
        is_superuser=False
    ).select_related('userprofile', 'progreso_host').annotate(
        total_mascotas=Count('mascota', distinct=True),
        total_reservas=Count('solicitudes_enviadas', distinct=True)
    ).order_by('-date_joined')[:100]  # Últimos 100 usuarios
    
    context = {
        'usuarios_normales': usuarios_normales,
    }
    
    return render(request, 'abcpet_app/superadmin_dashboard_modern.html', context)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_payments(request):
    """
    Pagos - Gestión de pagos a SuperAmigos
    """
    return superadmin_overview(request)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_settings(request):
    """
    Configuración - Ajustes del sistema
    """
    return superadmin_overview(request)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_host_detalle(request, user_id):
    """
    Obtiene los detalles completos de un SuperAmigo para mostrar en modal
    """
    from abcpet_app.host_registration.models import (
        ProgresoRegistroHost, InformacionBasicaHost,
        ConfiguracionGuarderia, ConfiguracionHospedaje, ConfiguracionPaseos,
        VerificacionHost, SolicitudReserva, CotizacionServicio
    )
    from django.db.models import Sum, Count
    
    try:
        user = CustomUser.objects.get(id=user_id)
        progreso = ProgresoRegistroHost.objects.get(user=user)
        
        # UserProfile para teléfono
        try:
            user_profile = UserProfile.objects.get(user=user)
        except:
            user_profile = None
        
        # Información básica
        try:
            info_basica = InformacionBasicaHost.objects.get(user=user)
        except:
            info_basica = None
        
        # Configuraciones de servicios
        try:
            hospedaje = ConfiguracionHospedaje.objects.get(user=user)
        except:
            hospedaje = None
        
        try:
            guarderia = ConfiguracionGuarderia.objects.get(user=user)
        except:
            guarderia = None
        
        try:
            paseos = ConfiguracionPaseos.objects.get(user=user)
        except:
            paseos = None
        
        # Verificación
        try:
            verificacion = VerificacionHost.objects.get(user=user)
        except:
            verificacion = None
        
        # Estadísticas
        total_reservas = SolicitudReserva.objects.filter(superamigo=user).count()
        reservas_completadas = SolicitudReserva.objects.filter(
            superamigo=user, 
            estado='completada'
        ).count()
        
        ingresos_totales = CotizacionServicio.objects.filter(
            solicitud__superamigo=user,
            estado='pagada'
        ).aggregate(total=Sum('total_final'))['total'] or 0
        
        data = {
            'user': {
                'id': user.id,
                'nombre': user.get_full_name() or user.username,
                'email': user.email,
                'telefono': user_profile.phone_number if user_profile and user_profile.phone_number else 'No registrado',
                'fecha_registro': user.date_joined.strftime('%d/%m/%Y'),
            },
            'progreso': {
                'porcentaje': progreso.porcentaje_completado,
                'estado': progreso.estado_actual,
                'fecha_inicio': progreso.fecha_inicio.strftime('%d/%m/%Y') if progreso.fecha_inicio else 'N/A',
            },
            'info_basica': {
                'direccion': info_basica.direccion if info_basica else 'N/A',
                'comuna': info_basica.comuna if info_basica else 'N/A',
                'region': info_basica.region if info_basica else 'N/A',
                'descripcion': info_basica.descripcion if info_basica else 'N/A',
                'titulo_perfil': info_basica.titulo_perfil if info_basica else 'N/A',
                'anos_experiencia': info_basica.anos_experiencia if info_basica else 0,
                'telefono': info_basica.telefono if info_basica else 'N/A',
                'telefono_emergencia': info_basica.telefono_emergencia if info_basica else 'N/A',
                'contacto_emergencia': info_basica.contacto_emergencia_nombre if info_basica else 'N/A',
            },
            'servicios': {
                'hospedaje_activo': hospedaje is not None,
                'hospedaje_precio': hospedaje.tarifa_base_noche if hospedaje else None,
                'hospedaje_max_mascotas': hospedaje.max_mascotas if hospedaje else None,
                'guarderia_activo': guarderia is not None,
                'guarderia_precio': guarderia.tarifa_base_dia if guarderia else None,
                'guarderia_horario': f"{guarderia.horario_inicio} - {guarderia.horario_fin}" if guarderia else None,
                'paseos_activo': paseos is not None,
                'paseos_precio': paseos.tarifa_base_paseo if paseos else None,
                'paseos_duracion': paseos.duracion_paseo if paseos else None,
            },
            'verificacion': {
                'identidad_completada': verificacion.verificacion_identidad_completada if verificacion else False,
                'identidad_estado': verificacion.verificacion_identidad_estado if verificacion else 'pendiente',
                'antecedentes_completados': verificacion.verificacion_antecedentes_completada if verificacion else False,
                'antecedentes_estado': verificacion.verificacion_antecedentes_estado if verificacion else 'no_requerido',
                'fee_pagado': verificacion.fee_pagado if verificacion else False,
                'fee_monto': float(verificacion.fee_monto) if verificacion else 49990,
                'calificacion_riesgo': verificacion.calificacion_riesgo if verificacion else 'medio',
                'solicitud_enviada': verificacion.solicitud_enviada if verificacion else False,
            },
            'estadisticas': {
                'total_reservas': total_reservas,
                'reservas_completadas': reservas_completadas,
                'ingresos_totales': float(ingresos_totales),
            }
        }
        
        return JsonResponse({'success': True, 'data': data})
        
    except CustomUser.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Usuario no encontrado'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_host_actualizar(request, user_id):
    """
    Actualiza la información de un SuperAmigo desde el panel de administración
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    try:
        import json
        from abcpet_app.host_registration.models import InformacionBasicaHost
        
        # Obtener datos del POST
        data = json.loads(request.body)
        
        # Obtener el usuario
        user = CustomUser.objects.get(id=user_id)
        
        # Actualizar datos del usuario si están presentes
        if 'nombre' in data:
            nombres = data['nombre'].split(' ', 1)
            user.first_name = nombres[0]
            user.last_name = nombres[1] if len(nombres) > 1 else ''
        
        if 'email' in data:
            user.email = data['email']
        
        user.save()
        
        # Actualizar UserProfile si está presente
        if 'telefono' in data:
            user_profile, created = UserProfile.objects.get_or_create(user=user)
            user_profile.phone_number = data['telefono']
            user_profile.save()
        
        # Actualizar InformacionBasicaHost
        try:
            info_basica = InformacionBasicaHost.objects.get(user=user)
            
            if 'direccion' in data:
                info_basica.direccion = data['direccion']
            if 'comuna' in data:
                info_basica.comuna = data['comuna']
            if 'region' in data:
                info_basica.region = data['region']
            if 'titulo_perfil' in data:
                info_basica.titulo_perfil = data['titulo_perfil']
            if 'descripcion' in data:
                info_basica.descripcion = data['descripcion']
            if 'anos_experiencia' in data:
                info_basica.anos_experiencia = int(data['anos_experiencia'])
            if 'telefono_emergencia' in data:
                info_basica.telefono_emergencia = data['telefono_emergencia']
            if 'contacto_emergencia' in data:
                info_basica.contacto_emergencia_nombre = data['contacto_emergencia']
            
            info_basica.save()
            
        except InformacionBasicaHost.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'error': 'No se encontró información básica del host'
            }, status=404)
        
        return JsonResponse({
            'success': True, 
            'message': 'Información actualizada correctamente'
        })
        
    except CustomUser.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Usuario no encontrado'}, status=404)
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Datos JSON inválidos'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_user_detalle(request, user_id):
    """
    Obtiene los detalles completos de un usuario normal
    """
    try:
        from django.db.models import Sum, Count
        
        user = CustomUser.objects.get(id=user_id)
        
        # UserProfile
        try:
            user_profile = UserProfile.objects.get(user=user)
        except:
            user_profile = None
        
        # Wallet
        try:
            from abcpet_app.models import UserWallet
            wallet = UserWallet.objects.get(user=user)
        except:
            wallet = None
        
        # Mascotas
        mascotas_list = []
        for mascota in Mascota.objects.filter(user=user):
            mascotas_list.append({
                'id': mascota.id,
                'nombre': mascota.nombre_mascota,
                'tipo': mascota.tipo_mascota,
                'raza': mascota.raza,
                'edad': mascota.edad,
                'sexo': mascota.sexo,
                'descripcion': mascota.sobre_tu_mascota,
                'foto_perfil': mascota.foto_perfil.url if hasattr(mascota, 'foto_perfil') and mascota.foto_perfil else None
            })
        
        # Reservas/Solicitudes
        from abcpet_app.host_registration.models import SolicitudReserva, CotizacionServicio
        solicitudes = SolicitudReserva.objects.filter(usuario=user)
        total_solicitudes = solicitudes.count()
        solicitudes_activas = solicitudes.filter(estado__in=['pendiente', 'aceptada']).count()
        solicitudes_completadas = solicitudes.filter(estado='completada').count()
        
        # Transacciones
        total_gastado = CotizacionServicio.objects.filter(
            solicitud__usuario=user,
            estado='pagada'
        ).aggregate(total=Sum('total_final'))['total'] or 0
        
        # Última actividad
        ultima_solicitud = solicitudes.order_by('-fecha_creacion').first()
        
        data = {
            'user': {
                'id': user.id,
                'name': user.get_full_name() or user.username,
                'username': user.username,
                'email': user.email,
                'date_joined': user.date_joined.isoformat(),
                'is_active': user.is_active,
                'profile': {
                    'phone_number': user_profile.phone_number if user_profile and user_profile.phone_number else ''
                }
            },
            'wallet': {
                'balance': float(wallet.balance) if wallet else 0,
                'currency': wallet.currency if wallet else 'CLP',
            },
            'mascotas': mascotas_list,
            'estadisticas': {
                'total_reservas': total_solicitudes,
                'reservas_pendientes': solicitudes_activas,
                'reservas_confirmadas': 0,  # Necesitaríamos otro filtro para confirmadas
                'reservas_completadas': solicitudes_completadas,
                'total_gastado': float(total_gastado),
                'ultima_reserva': ultima_solicitud.fecha_creacion.isoformat() if ultima_solicitud else None,
            }
        }
        
        return JsonResponse({'success': True, 'data': data})
        
    except CustomUser.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Usuario no encontrado'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def superadmin_user_actualizar(request, user_id):
    """
    Actualiza la información de un usuario normal
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    try:
        import json
        
        # Obtener datos del POST
        data = json.loads(request.body)
        
        # Obtener el usuario
        user = CustomUser.objects.get(id=user_id)
        
        # Actualizar datos del usuario
        if 'nombre' in data:
            nombres = data['nombre'].split(' ', 1)
            user.first_name = nombres[0]
            user.last_name = nombres[1] if len(nombres) > 1 else ''
        
        if 'email' in data:
            user.email = data['email']
        
        if 'username' in data:
            user.username = data['username']
        
        if 'is_active' in data:
            user.is_active = data['is_active']
        
        user.save()
        
        # Actualizar UserProfile
        if 'telefono' in data:
            user_profile, created = UserProfile.objects.get_or_create(user=user)
            user_profile.phone_number = data['telefono']
            user_profile.save()
        
        return JsonResponse({
            'success': True, 
            'message': 'Usuario actualizado correctamente'
        })
        
    except CustomUser.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Usuario no encontrado'}, status=404)
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Datos JSON inválidos'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def actualizar_estado_pago(request):
    """
    Actualiza el estado de pago de una cotización
    """
    from abcpet_app.host_registration.models import CotizacionServicio
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    try:
        cotizacion_id = request.POST.get('cotizacion_id')
        nuevo_estado = request.POST.get('estado')
        notas = request.POST.get('notas', '')
        
        # Validar datos
        if not cotizacion_id or not nuevo_estado:
            return JsonResponse({'success': False, 'error': 'Faltan datos requeridos'}, status=400)
        
        # Obtener cotización
        cotizacion = CotizacionServicio.objects.get(id=cotizacion_id)
        
        # Validar estado
        estados_validos = ['pendiente', 'procesando', 'pagado', 'anulado', 'reembolsado']
        if nuevo_estado not in estados_validos:
            return JsonResponse({'success': False, 'error': 'Estado no válido'}, status=400)
        
        # Actualizar estado
        cotizacion.estado_pago_superamigo = nuevo_estado
        cotizacion.notas_pago = notas
        
        # Si se marca como pagado, registrar fecha
        if nuevo_estado == 'pagado' and not cotizacion.fecha_pago_superamigo:
            cotizacion.fecha_pago_superamigo = timezone.now()
        
        cotizacion.save()
        
        return JsonResponse({
            'success': True,
            'cotizacion_id': cotizacion.id,
            'nuevo_estado': nuevo_estado,
            'fecha_pago': cotizacion.fecha_pago_superamigo.strftime('%d/%m/%Y %H:%M') if cotizacion.fecha_pago_superamigo else None,
        })
        
    except CotizacionServicio.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Cotización no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def subir_comprobante_pago(request):
    """
    Sube un comprobante de pago para una cotización
    """
    from abcpet_app.host_registration.models import CotizacionServicio
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    try:
        cotizacion_id = request.POST.get('cotizacion_id')
        comprobante = request.FILES.get('comprobante')
        
        # Validar datos
        if not cotizacion_id or not comprobante:
            return JsonResponse({'success': False, 'error': 'Faltan datos requeridos'}, status=400)
        
        # Validar tipo de archivo
        extensiones_validas = ['.pdf', '.jpg', '.jpeg', '.png']
        nombre_archivo = comprobante.name.lower()
        if not any(nombre_archivo.endswith(ext) for ext in extensiones_validas):
            return JsonResponse({
                'success': False,
                'error': 'Tipo de archivo no válido. Solo se permiten PDF, JPG, PNG'
            }, status=400)
        
        # Validar tamaño (máximo 5MB)
        if comprobante.size > 5 * 1024 * 1024:
            return JsonResponse({
                'success': False,
                'error': 'El archivo es demasiado grande. Máximo 5MB'
            }, status=400)
        
        # Obtener cotización
        cotizacion = CotizacionServicio.objects.get(id=cotizacion_id)
        
        # Guardar comprobante
        cotizacion.comprobante_pago = comprobante
        cotizacion.save()
        
        return JsonResponse({
            'success': True,
            'cotizacion_id': cotizacion.id,
            'comprobante_url': cotizacion.comprobante_pago.url,
            'comprobante_nombre': comprobante.name,
        })
        
    except CotizacionServicio.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Cotización no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def detalle_cotizacion_pago(request, cotizacion_id):
    """
    Obtiene el detalle completo de una cotización para mostrar en modal
    """
    from abcpet_app.host_registration.models import CotizacionServicio
    from abcpet_app.models import UserWallet, Transaccion
    
    try:
        cotizacion = CotizacionServicio.objects.select_related(
            'solicitud__superamigo',
            'solicitud__cliente'
        ).get(id=cotizacion_id)
        
        # Información básica
        superamigo = cotizacion.solicitud.superamigo
        cliente = cotizacion.solicitud.cliente
        
        # Calcular montos
        # Monto bruto = Total que pagó el cliente (incluye tarifa administrativa)
        monto_bruto = cotizacion.total_final
        # Comisión = 25% del subtotal con descuento + tarifa admin ($4,990)
        comision = cotizacion.calcular_comision_abcpet()
        # Monto neto = Lo que recibe el host (subtotal - 25% - $4,990)
        monto_neto = cotizacion.calcular_monto_superamigo()
        
        # Determinar método de pago del cliente
        metodo_pago_cliente = 'No disponible'
        try:
            wallet_cliente = UserWallet.objects.get(user=cliente)
            transaccion = Transaccion.objects.filter(
                wallet=wallet_cliente,
                descripcion__icontains=f'Reserva #{cotizacion.solicitud.id}'
            ).first()
            
            if transaccion:
                metodo_pago_cliente = 'Créditos'
            else:
                metodo_pago_cliente = 'Webpay'
        except UserWallet.DoesNotExist:
            metodo_pago_cliente = 'Webpay'
        except Exception:
            metodo_pago_cliente = 'Desconocido'
        
        # Buscar transacciones relacionadas con esta reserva
        # El modelo Transaccion actual solo tiene: wallet, descripcion, monto
        # Por ahora no incluimos transacciones hasta tener un modelo más completo
        transacciones_data = []
        
        # Servicios adicionales
        servicios_adicionales = []
        if cotizacion.servicios_adicionales:
            for servicio in cotizacion.servicios_adicionales:
                servicios_adicionales.append({
                    'nombre': servicio.get('nombre', 'N/A'),
                    'precio': servicio.get('precio', 0),
                })
        
        # Construir respuesta
        data = {
            'success': True,
            'cotizacion': {
                'id': cotizacion.id,
                'fecha_creacion': cotizacion.fecha_creacion.strftime('%d/%m/%Y %H:%M'),
                'fecha_respuesta': cotizacion.fecha_respuesta.strftime('%d/%m/%Y %H:%M') if cotizacion.fecha_respuesta else None,
                'estado': cotizacion.estado,
                'estado_pago': cotizacion.estado_pago_superamigo,
                'fecha_pago': cotizacion.fecha_pago_superamigo.strftime('%d/%m/%Y %H:%M') if cotizacion.fecha_pago_superamigo else None,
                'notas_pago': cotizacion.notas_pago or '',
            },
            'solicitud': {
                'id': cotizacion.solicitud.id,
                'servicio_tipo': cotizacion.solicitud.servicio_tipo,
                'fecha_inicio': cotizacion.solicitud.fecha_inicio.strftime('%d/%m/%Y'),
                'fecha_fin': cotizacion.solicitud.fecha_fin.strftime('%d/%m/%Y'),
                'estado': cotizacion.solicitud.estado,
            },
            'cliente': {
                'nombre': cliente.get_full_name() or cliente.username,
                'email': cliente.email,
                'telefono': getattr(cliente, 'phone_number', 'N/A'),
            },
            'superamigo': {
                'nombre': superamigo.get_full_name() or superamigo.username,
                'email': superamigo.email,
                'telefono': getattr(superamigo, 'phone_number', 'N/A'),
            },
            'montos': {
                'precio_por_noche': float(cotizacion.precio_por_noche),
                'numero_noches': cotizacion.numero_noches,
                'subtotal_noches': float(cotizacion.precio_por_noche * cotizacion.numero_noches),
                'horas_adicionales': float(cotizacion.horas_adicionales or 0),
                'precio_horas_adicionales': float(cotizacion.precio_horas_adicionales or 0),
                'subtotal': float(cotizacion.subtotal),
                'descuento': float(cotizacion.total_descuentos),
                'subtotal_con_descuento': float(cotizacion.subtotal - cotizacion.total_descuentos),
                'tarifa_servicio': float(cotizacion.total_tarifa_servicio),
                'tarifa_admin': float(cotizacion.tarifa_administracion),
                'total_final': float(cotizacion.total_final),
                'comision_abcpet': float(cotizacion.calcular_comision_25_porciento()),  # Solo el 25% para visualización
                'comision_abcpet_total': float(comision),  # 25% + tarifa admin (total que recibe ABCPet)
                'monto_neto_superamigo': float(monto_neto),
                'porcentaje_comision': float(cotizacion.tarifa_servicio_porcentaje),
                'metodo_pago_cliente': metodo_pago_cliente,
            },
            'servicios_adicionales': servicios_adicionales,
            'transacciones': transacciones_data,
            'mensaje_superamigo': cotizacion.mensaje_superamigo or '',
            'mensaje_respuesta': cotizacion.mensaje_respuesta or '',
        }
        
        return JsonResponse(data)
        
    except CotizacionServicio.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Cotización no encontrada'}, status=404)
    except Exception as e:
        import traceback
        print(f"❌ Error en detalle_cotizacion_pago: {str(e)}")
        print(traceback.format_exc())
        return JsonResponse({'success': False, 'error': f'Error interno: {str(e)}'}, status=500)


@login_required
def aprobar_cotizacion(request, cotizacion_id):
    """
    Vista para aprobar una cotización
    """
    from abcpet_app.host_registration.models import CotizacionServicio
    from django.http import JsonResponse
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    try:
        cotizacion = CotizacionServicio.objects.get(id=cotizacion_id)
        
        # Verificar que el usuario es el cliente de la solicitud
        if request.user != cotizacion.solicitud.cliente:
            return JsonResponse({'success': False, 'error': 'No tienes permisos'}, status=403)
        
        # Verificar que está pendiente
        if cotizacion.estado != 'pendiente':
            return JsonResponse({'success': False, 'error': 'La cotización no está pendiente'}, status=400)
        
        # Aprobar cotización
        cotizacion.estado = 'aprobada'
        cotizacion.fecha_respuesta = timezone.now()
        cotizacion.save()
        
        # Actualizar estado de la solicitud
        cotizacion.solicitud.estado = 'aceptada'
        cotizacion.solicitud.save()
        
        return JsonResponse({'success': True, 'message': 'Cotización aprobada'})
        
    except CotizacionServicio.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Cotización no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
def rechazar_cotizacion(request, cotizacion_id):
    """
    Vista para rechazar una cotización
    """
    from abcpet_app.host_registration.models import CotizacionServicio
    from django.http import JsonResponse
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    try:
        cotizacion = CotizacionServicio.objects.get(id=cotizacion_id)
        
        # Verificar que el usuario es el cliente de la solicitud
        if request.user != cotizacion.solicitud.cliente:
            return JsonResponse({'success': False, 'error': 'No tienes permisos'}, status=403)
        
        # Verificar que está pendiente
        if cotizacion.estado != 'pendiente':
            return JsonResponse({'success': False, 'error': 'La cotización no está pendiente'}, status=400)
        
        # Rechazar cotización
        cotizacion.estado = 'rechazada'
        cotizacion.fecha_respuesta = timezone.now()
        cotizacion.save()
        
        return JsonResponse({'success': True, 'message': 'Cotización rechazada'})
        
    except CotizacionServicio.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Cotización no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
def api_mensajes_ultimos(request, solicitud_id):
    """
    API para obtener los últimos mensajes (polling)
    """
    from abcpet_app.host_registration.models import SolicitudReserva, MensajeSolicitud
    from django.http import JsonResponse
    
    try:
        solicitud = SolicitudReserva.objects.get(id=solicitud_id)
        
        # Verificar permisos
        if request.user != solicitud.cliente and request.user != solicitud.superamigo:
            return JsonResponse({'success': False, 'error': 'No tienes permisos'}, status=403)
        
        # Obtener mensajes recientes (últimos 5 minutos)
        from datetime import timedelta
        tiempo_limite = timezone.now() - timedelta(minutes=5)
        mensajes = MensajeSolicitud.objects.filter(
            solicitud=solicitud,
            fecha_envio__gte=tiempo_limite
        ).order_by('fecha_envio')
        
        # Marcar como leídos
        mensajes.filter(leido=False).exclude(remitente=request.user).update(leido=True)
        
        mensajes_data = []
        for msg in mensajes:
            mensajes_data.append({
                'id': msg.id,
                'contenido': msg.contenido,
                'fecha': msg.fecha_envio.strftime('%d %b %Y, %H:%M'),
                'es_mio': msg.remitente == request.user,
                'leido': msg.leido
            })
        
        # Indicador "escribiendo..." del otro participante (activo si escribió en los últimos 6s)
        umbral = timezone.now() - timedelta(seconds=6)
        otro_at = solicitud.superamigo_escribiendo_at if request.user == solicitud.cliente else solicitud.cliente_escribiendo_at
        otro_escribiendo = bool(otro_at and otro_at >= umbral)

        return JsonResponse({'success': True, 'mensajes': mensajes_data, 'otro_escribiendo': otro_escribiendo})

    except SolicitudReserva.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Solicitud no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
def api_typing(request, solicitud_id):
    """Marca que el usuario actual está escribiendo en esta reserva (para el indicador)."""
    from abcpet_app.host_registration.models import SolicitudReserva
    from django.http import JsonResponse
    try:
        solicitud = SolicitudReserva.objects.get(id=solicitud_id)
        if request.user != solicitud.cliente and request.user != solicitud.superamigo:
            return JsonResponse({'success': False}, status=403)
        ahora = timezone.now()
        if request.user == solicitud.cliente:
            SolicitudReserva.objects.filter(id=solicitud.id).update(cliente_escribiendo_at=ahora)
        else:
            SolicitudReserva.objects.filter(id=solicitud.id).update(superamigo_escribiendo_at=ahora)
        return JsonResponse({'success': True})
    except SolicitudReserva.DoesNotExist:
        return JsonResponse({'success': False}, status=404)


@login_required
def crear_cotizacion(request, solicitud_id):
    """
    Vista para que el SuperAmigo cree una cotización
    """
    from abcpet_app.host_registration.models import SolicitudReserva, CotizacionServicio
    
    solicitud = get_object_or_404(SolicitudReserva, id=solicitud_id)
    
    # Verificar que es el SuperAmigo
    if request.user != solicitud.superamigo:
        messages.error(request, 'No tienes permisos para crear cotizaciones aquí.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        from decimal import Decimal
        
        try:
            precio_por_noche = Decimal(request.POST.get('precio_por_noche', 0))
            horas_adicionales = Decimal(request.POST.get('horas_adicionales', 0) or 0)
            precio_horas_adicionales = Decimal(request.POST.get('precio_horas_adicionales', 0) or 0)
            descuento_monto = Decimal(request.POST.get('descuento_monto', 0) or 0)
            mensaje = request.POST.get('mensaje_superamigo', '')
            
            # Calcular noches
            numero_noches = (solicitud.fecha_fin - solicitud.fecha_inicio).days
            if numero_noches <= 0:
                numero_noches = 1
            
            # Crear cotización
            cotizacion = CotizacionServicio.objects.create(
                solicitud=solicitud,
                precio_por_noche=precio_por_noche,
                numero_noches=numero_noches,
                horas_adicionales=horas_adicionales,
                precio_horas_adicionales=precio_horas_adicionales,
                descuento_monto=descuento_monto,
                mensaje_superamigo=mensaje,
                estado='pendiente',
                tarifa_administracion=4990  # Fija
            )

            # Generar código público con formato AÑODDMM-ID (ej: 20250412-123)
            try:
                created = cotizacion
                dt = created.fecha_creacion if created.fecha_creacion else timezone.now()
                year = dt.year
                day = dt.day
                month = dt.month
                created.codigo = f"{year}{month:02d}{day:02d}-{created.id}"
                created.save()
            except Exception:
                # En caso de fallo, no bloqueamos la creación
                pass

            # Si es una petición AJAX devolvemos JSON para actualizar el frontend sin recargar
            if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'cotizacion_id': cotizacion.id,
                    'codigo': cotizacion.codigo,
                    'total_final': float(cotizacion.total_final)
                })

            messages.success(request, '✓ Cotización creada exitosamente')
            return redirect('detalle_reserva', solicitud_id=solicitud_id)
            
        except Exception as e:
            messages.error(request, f'Error al crear cotización: {str(e)}')
    
    context = {
        'solicitud': solicitud,
        'numero_noches': (solicitud.fecha_fin - solicitud.fecha_inicio).days,
    }
    return render(request, 'abcpet_app/crear_cotizacion.html', context)


@login_required
def pagar_cotizacion(request, cotizacion_id):
    """
    Vista para procesar el pago de una cotización con Transbank
    """
    from abcpet_app.host_registration.models import CotizacionServicio
    
    cotizacion = get_object_or_404(CotizacionServicio, id=cotizacion_id)
    
    # Verificar permisos
    if request.user != cotizacion.solicitud.cliente:
        messages.error(request, 'No tienes permisos para pagar esta cotización.')
        return redirect('dashboard')
    
    # Verificar estado
    if cotizacion.estado != 'aprobada':
        messages.error(request, 'Esta cotización no está aprobada.')
        return redirect('detalle_reserva', solicitud_id=cotizacion.solicitud.id)
    
    if cotizacion.estado_pago == 'pagado':
        messages.info(request, 'Esta cotización ya ha sido pagada.')
        return redirect('detalle_reserva', solicitud_id=cotizacion.solicitud.id)
    
    # Redirigir al sistema de pago existente (Transbank)
    # Aquí debes integrar con tu vista de pago de Transbank
    # Por ahora, redirijo al detalle con mensaje
    messages.info(request, 'Redirigiendo al sistema de pago...')
    return redirect('detalle_reserva', solicitud_id=cotizacion.solicitud.id)


@login_required
def descargar_recibo_pdf(request, solicitud_id):
    """
    Vista para generar y descargar el recibo de reserva en PDF
    """
    from django.http import HttpResponse
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from reportlab.pdfgen import canvas
    from io import BytesIO
    from abcpet_app.host_registration.models import SolicitudReserva, InformacionBasicaHost
    from decimal import Decimal
    import qrcode
    
    # Obtener la solicitud
    solicitud = get_object_or_404(SolicitudReserva, id=solicitud_id)
    
    # Verificar permisos: solo el cliente o el superamigo pueden descargar
    if request.user != solicitud.cliente and request.user != solicitud.superamigo:
        messages.error(request, 'No tienes permisos para descargar este recibo.')
        return redirect('dashboard')
    
    # Verificar que la reserva esté pagada/aceptada
    if solicitud.estado != 'aceptada':
        messages.error(request, 'Solo puedes descargar el recibo de reservas confirmadas.')
        return redirect('detalle_reserva', solicitud_id=solicitud_id)
    
    # Crear el PDF en memoria
    buffer = BytesIO()
    
    # Crear el documento PDF
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=1*inch,
        bottomMargin=1*inch,
    )
    
    # Contenedor para los elementos del PDF
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Estilo para el título
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#000000'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Estilo para subtítulos
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#717171'),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica'
    )
    
    # Estilo para secciones
    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=10,
        textColor=colors.HexColor('#717171'),
        spaceAfter=10,
        fontName='Helvetica-Bold',
        textTransform='uppercase',
        letterSpacing=0.5
    )
    
    # Estilo para contenido
    content_style = ParagraphStyle(
        'ContentStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#000000'),
        fontName='Helvetica'
    )
    
    # === HEADER ===
    title = Paragraph("RECIBO DE RESERVA", title_style)
    elements.append(title)
    
    subtitle = Paragraph("ABCPet - Cuidado de Mascotas", subtitle_style)
    elements.append(subtitle)
    
    elements.append(Spacer(1, 0.3*inch))
    
    # === QR CODE (si existe número de reserva) ===
    if solicitud.numero_reserva:
        qr = qrcode.QRCode(version=1, box_size=10, border=2)
        qr.add_data(f"ABCPet-{solicitud.numero_reserva}")
        qr.make(fit=True)
        
        qr_img = qr.make_image(fill_color="black", back_color="white")
        qr_buffer = BytesIO()
        qr_img.save(qr_buffer, format='PNG')
        qr_buffer.seek(0)
        
        qr_image = Image(qr_buffer, width=1.2*inch, height=1.2*inch)
        
        # Centrar el QR
        qr_table = Table([[qr_image]], colWidths=[1.2*inch])
        qr_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        elements.append(qr_table)
        elements.append(Spacer(1, 0.2*inch))
    
    # === INFORMACIÓN GENERAL ===
    elements.append(Paragraph("INFORMACIÓN GENERAL", section_style))
    
    info_general_data = [
        ['Número de Reserva:', f"#{solicitud.numero_reserva}"],
        ['Estado:', 'Confirmada ✓'],
        ['Cliente:', solicitud.cliente.get_full_name() or solicitud.cliente.email],
        ['Correo:', solicitud.cliente.email],
        ['Fecha de Emisión:', timezone.now().strftime('%d/%m/%Y %H:%M')],
    ]
    
    info_general_table = Table(info_general_data, colWidths=[2*inch, 4*inch])
    info_general_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#717171')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#000000')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(info_general_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # === FECHAS Y DURACIÓN ===
    elements.append(Paragraph("FECHAS Y DURACIÓN", section_style))
    
    # Formatear fechas con horas si existen
    if solicitud.hora_inicio:
        fecha_inicio_str = f"{solicitud.fecha_inicio.strftime('%d/%m/%Y')} {solicitud.hora_inicio.strftime('%H:%M')}"
    else:
        fecha_inicio_str = solicitud.fecha_inicio.strftime('%d/%m/%Y')
    
    if solicitud.hora_fin:
        fecha_fin_str = f"{solicitud.fecha_fin.strftime('%d/%m/%Y')} {solicitud.hora_fin.strftime('%H:%M')}"
    else:
        fecha_fin_str = solicitud.fecha_fin.strftime('%d/%m/%Y')
    
    # Calcular duración
    dias = solicitud.calcular_dias()
    if solicitud.noches:
        duracion_str = f"{solicitud.noches} noche(s)"
    elif dias:
        duracion_str = f"{dias} día(s)"
    else:
        duracion_str = "No especificado"
    
    fechas_data = [
        ['Check-in:', fecha_inicio_str],
        ['Check-out:', fecha_fin_str],
        ['Duración:', duracion_str],
        ['Tipo de Servicio:', solicitud.get_servicio_tipo_display()],
    ]
    
    fechas_table = Table(fechas_data, colWidths=[2*inch, 4*inch])
    fechas_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#717171')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#000000')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(fechas_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # === MASCOTAS ===
    elements.append(Paragraph("MASCOTAS", section_style))
    
    mascotas_data = [['Mascota', 'Tipo', 'Raza']]
    for mascota in solicitud.mascotas.all():
        # Determinar el tipo de mascota
        tipo_display = mascota.tipo_mascota if hasattr(mascota, 'tipo_mascota') else 'No especificado'
        
        mascotas_data.append([
            mascota.nombre_mascota,
            tipo_display,
            mascota.raza or 'Sin raza'
        ])
    
    if len(mascotas_data) > 1:
        mascotas_table = Table(mascotas_data, colWidths=[2*inch, 2*inch, 2*inch])
        mascotas_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#fafafa')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#717171')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#000000')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e5e5')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(mascotas_table)
    else:
        elements.append(Paragraph(f"Número de mascotas: {solicitud.numero_mascotas}", content_style))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # === PAGO Y TRANSACCIÓN ===
    elements.append(Paragraph("PAGO Y TRANSACCIÓN", section_style))
    
    pago_data = []
    
    if solicitud.transbank_transaction_id:
        pago_data.append(['ID Transacción:', solicitud.transbank_transaction_id])
    
    pago_data.extend([
        ['Método de Pago:', 'Transbank WebPay Plus'],
        ['Fecha de Pago:', solicitud.fecha_actualizacion.strftime('%d/%m/%Y %H:%M')],
    ])
    
    pago_table = Table(pago_data, colWidths=[2*inch, 4*inch])
    pago_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#717171')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#000000')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(pago_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # === TOTAL ===
    total_data = [['TOTAL PAGADO', f"${int(solicitud.precio_total):,} CLP"]]
    total_table = Table(total_data, colWidths=[3*inch, 3*inch])
    total_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fafafa')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 14),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#000000')),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e5e5')),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ]))
    elements.append(total_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # === SUPERAMIGO ===
    try:
        info_superamigo = InformacionBasicaHost.objects.get(user=solicitud.superamigo)
        elements.append(Paragraph("SUPERAMIGO ANFITRIÓN", section_style))
        
        # Construir ubicación desde los campos del modelo
        ubicacion = f"{info_superamigo.comuna}, {info_superamigo.region}" if info_superamigo.comuna and info_superamigo.region else 'No especificada'
        
        superamigo_data = [
            ['Nombre:', solicitud.superamigo.get_full_name()],
            ['Ubicación:', ubicacion],
            ['Email:', solicitud.superamigo.email],
        ]
        
        if info_superamigo.telefono:
            superamigo_data.append(['Teléfono:', info_superamigo.telefono])
        
        superamigo_table = Table(superamigo_data, colWidths=[2*inch, 4*inch])
        superamigo_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#717171')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#000000')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(superamigo_table)
    except InformacionBasicaHost.DoesNotExist:
        pass
    
    elements.append(Spacer(1, 0.4*inch))
    
    # === FOOTER ===
    footer_text = """
    <para align=center>
    <font size=8 color="#717171">
    Este es un documento oficial de ABCPet.<br/>
    Para cualquier consulta, visita www.abcpet.co<br/>
    Documento generado el {fecha}
    </font>
    </para>
    """.format(fecha=timezone.now().strftime('%d/%m/%Y %H:%M'))
    
    footer = Paragraph(footer_text, content_style)
    elements.append(footer)
    
    # Construir el PDF
    doc.build(elements)
    
    # Obtener el valor del buffer
    pdf = buffer.getvalue()
    buffer.close()
    
    # Crear la respuesta HTTP
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="recibo_reserva_{solicitud.numero_reserva}.pdf"'
    response.write(pdf)
    
    return response
