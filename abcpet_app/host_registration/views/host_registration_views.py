"""
Host Registration Views Module
=============================

Contiene todas las vistas relacionadas con el registro y gestión de hosts ABCPet.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.exceptions import ValidationError
from django.db import models

from abcpet_app.models import ABCPetHost, UserProfile
from abcpet_app.forms import ABCPetHostForm
from .base_views import BaseHostView
from ..utils.validators import validate_host_data
from ..utils.helpers import get_available_comunas, map_comuna_to_host


class HostRegistrationView(BaseHostView):
    """Vista principal para el registro de hosts usando CBV"""
    
    template_name = 'host_registration/register_host.html'
    form_class = ABCPetHostForm
    success_url = 'register_host_success'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'user_profile': self.get_user_profile(),
            'comunas_disponibles': get_available_comunas(),
            'step': 'main',
            'progress': 0
        })
        return context
    
    def form_valid(self, form):
        host = form.save(commit=False)
        host.user = self.request.user
        host.aprobado = True  # Auto-aprobar por ahora
        host.save()
        messages.success(self.request, '¡Registro exitoso! Bienvenido a ABCPet Host.')
        return super().form_valid(form)


@login_required
def register_host(request):
    """
    Vista principal de registro de host (FBV - mantenida por compatibilidad)
    """
    user = request.user

    # Verifica si el usuario ya tiene un registro ABCPetHost
    existing_host = ABCPetHost.objects.filter(user=user).first()
    if existing_host:
        if request.GET.get('success'):
            return redirect('register_host_success')
        return redirect('provider_profile')

    # Obtener perfil del usuario para pre-llenar campos
    try:
        user_profile = UserProfile.objects.get(user=user)
        profile_comuna = user_profile.comuna
        profile_direccion = user_profile.calle_numero
    except UserProfile.DoesNotExist:
        user_profile = None
        profile_comuna = None
        profile_direccion = None

    # Definir comunas disponibles para ABCPet Host
    comunas_disponibles = get_available_comunas()
    
    # Verificar si la comuna del perfil está en las disponibles
    comuna_valida = False
    comuna_mapeada = None
    direccion_prellenada = None
    
    if profile_comuna:
        comuna_mapeada = map_comuna_to_host(profile_comuna)
        if comuna_mapeada:
            comuna_valida = True
            direccion_prellenada = profile_direccion

    # Maneja la creación de un nuevo registro ABCPetHost
    if request.method == 'POST':
        print("Formulario recibido")
        form = ABCPetHostForm(request.POST, request.FILES)
        
        if form.is_valid():
            print("Formulario válido")
            host = form.save(commit=False)
            host.user = request.user
            host.aprobado = True
            host.save()
            messages.success(request, '¡Registro exitoso! Bienvenido a ABCPet Host.')
            return redirect('register_host_success')
        else:
            print("Formulario inválido")
            print(form.errors)
            messages.error(request, 'Por favor corrija los errores en el formulario.')
    else:
        # Crear formulario con datos pre-llenados si es válido
        initial_data = {}
        if comuna_valida and comuna_mapeada:
            initial_data['comuna_host'] = comuna_mapeada
        if direccion_prellenada:
            initial_data['direccion'] = direccion_prellenada
            
        form = ABCPetHostForm(initial=initial_data)

    context = {
        'form': form,
        'user_profile': user_profile,
        'profile_comuna': profile_comuna,
        'profile_direccion': profile_direccion,
        'comuna_valida': comuna_valida,
        'comunas_disponibles': comunas_disponibles,
        'comuna_mapeada': comuna_mapeada,
        'direccion_prellenada': direccion_prellenada,
        'step': 'main',
        'progress': 0
    }

    return render(request, 'host_registration/register_host.html', context)


@login_required
def register_host_success(request):
    """
    Vista para mostrar el mensaje de éxito después de registrarse como ABCPet Host
    """
    try:
        host = ABCPetHost.objects.get(user=request.user, aprobado=True)
        context = {
            'host': host,
            'user': request.user,
            'step': 'success',
            'progress': 100
        }
        return render(request, 'host_registration/register_host_success.html', context)
    except ABCPetHost.DoesNotExist:
        messages.error(request, 'No se encontró un registro de host aprobado.')
        return redirect('register_host')


@login_required 
def register_host_step1(request):
    """
    Primer paso del registro multi-paso: Información básica
    """
    user = request.user
    
    # Verificar si ya existe un host
    existing_host = ABCPetHost.objects.filter(user=user).first()
    if existing_host:
        return redirect('register_host_success')
    
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        messages.error(request, 'Debe completar su perfil antes de registrarse como host.')
        return redirect('edit_profile')
    
    if request.method == 'POST':
        form = ABCPetHostForm(request.POST, request.FILES)
        if form.is_valid():
            # Guardar temporalmente en sesión
            request.session['host_step1_data'] = form.cleaned_data
            return redirect('register_host_step2')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario.')
    else:
        # Pre-llenar con datos del perfil
        initial_data = {
            'nombre_host': f"{user.first_name} {user.last_name}",
            'email_host': user.email,
            'telefono_host': getattr(profile, 'telefono', ''),
            'direccion': getattr(profile, 'calle_numero', ''),
            'comuna_host': map_comuna_to_host(getattr(profile, 'comuna', '')),
        }
        form = ABCPetHostForm(initial=initial_data)
    
    context = {
        'form': form,
        'profile': profile,
        'step': 'step1',
        'progress': 33,
        'step_title': 'Información Básica',
        'step_description': 'Completa tu información personal y de contacto'
    }
    
    return render(request, 'host_registration/register_host_step1.html', context)


@login_required
def register_host_step2(request):
    """
    Segundo paso del registro multi-paso: Servicios y precios
    """
    user = request.user
    
    # Verificar que se completó el paso 1
    if 'host_step1_data' not in request.session:
        messages.error(request, 'Debe completar el paso 1 primero.')
        return redirect('register_host_step1')
    
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        return redirect('edit_profile')
    
    if request.method == 'POST':
        form = ABCPetHostForm(request.POST, request.FILES)
        if form.is_valid():
            # Guardar en sesión
            request.session['host_step2_data'] = form.cleaned_data
            return redirect('register_host_step3')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario.')
    else:
        form = ABCPetHostForm()
    
    context = {
        'form': form,
        'profile': profile,
        'step': 'step2',
        'progress': 66,
        'step_title': 'Servicios y Precios',
        'step_description': 'Define los servicios que ofreces y sus precios'
    }
    
    return render(request, 'host_registration/register_host_step2.html', context)


@login_required
def register_host_step3(request):
    """
    Tercer paso del registro multi-paso: Fotos y finalización
    """
    user = request.user
    
    # Verificar que se completaron los pasos anteriores
    if 'host_step1_data' not in request.session or 'host_step2_data' not in request.session:
        messages.error(request, 'Debe completar los pasos anteriores primero.')
        return redirect('register_host_step1')
    
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        return redirect('edit_profile')
    
    if request.method == 'POST':
        form = ABCPetHostForm(request.POST, request.FILES)
        if form.is_valid():
            # Combinar todos los datos de los pasos
            step1_data = request.session.get('host_step1_data', {})
            step2_data = request.session.get('host_step2_data', {})
            step3_data = form.cleaned_data
            
            # Crear el host con todos los datos
            host = ABCPetHost.objects.create(
                user=user,
                aprobado=True,
                **step1_data,
                **step2_data,
                **step3_data
            )
            
            # Limpiar la sesión
            request.session.pop('host_step1_data', None)
            request.session.pop('host_step2_data', None)
            
            messages.success(request, '¡Registro completado exitosamente!')
            return redirect('register_host_success')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario.')
    else:
        form = ABCPetHostForm()
    
    context = {
        'form': form,
        'profile': profile,
        'step': 'step3',
        'progress': 100,
        'step_title': 'Fotos y Finalización',
        'step_description': 'Sube fotos de tu espacio y finaliza tu registro'
    }
    
    return render(request, 'host_registration/register_host_step3.html', context)


@require_http_methods(["POST"])
@csrf_exempt
def validate_host_field(request):
    """
    Validación AJAX de campos individuales del formulario
    """
    field_name = request.POST.get('field_name')
    field_value = request.POST.get('field_value')
    
    try:
        is_valid, message = validate_host_data(field_name, field_value)
        return JsonResponse({
            'valid': is_valid,
            'message': message
        })
    except Exception as e:
        return JsonResponse({
            'valid': False,
            'message': f'Error de validación: {str(e)}'
        })


@require_http_methods(["GET"])
def get_pricing_suggestions(request):
    """
    API para obtener sugerencias de precios basadas en la comuna
    """
    comuna = request.GET.get('comuna')
    
    if not comuna:
        return JsonResponse({'error': 'Comuna requerida'}, status=400)
    
    # Calcular precios promedio por comuna
    suggestions = ABCPetHost.objects.filter(
        comuna_host=comuna,
        aprobado=True
    ).aggregate(
        avg_hotel=models.Avg('precio_hotel_dia'),
        avg_paseo=models.Avg('precio_paseo'),
        avg_casa=models.Avg('precio_cuidado_casa_dia'),
        avg_guarderia=models.Avg('precio_guarderia_dia')
    )
    
    return JsonResponse({
        'suggestions': {
            'hotel_dia': int(suggestions.get('avg_hotel') or 25000),
            'paseo': int(suggestions.get('avg_paseo') or 15000),
            'cuidado_casa_dia': int(suggestions.get('avg_casa') or 30000),
            'guarderia_dia': int(suggestions.get('avg_guarderia') or 20000),
        }
    })


@login_required
def edit_host_profile(request):
    """
    Vista para editar el perfil de host existente
    """
    try:
        host = ABCPetHost.objects.get(user=request.user)
    except ABCPetHost.DoesNotExist:
        messages.error(request, 'No tienes un perfil de host registrado.')
        return redirect('register_host')
    
    if request.method == 'POST':
        form = ABCPetHostForm(request.POST, request.FILES, instance=host)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil de host actualizado exitosamente.')
            return redirect('host_dashboard')
        else:
            messages.error(request, 'Por favor corrija los errores en el formulario.')
    else:
        form = ABCPetHostForm(instance=host)
    
    context = {
        'form': form,
        'host': host,
        'editing': True,
        'step': 'edit',
        'progress': 100
    }
    
    return render(request, 'host_registration/edit_host_profile.html', context)


@login_required
def host_dashboard(request):
    """
    Dashboard principal para hosts registrados
    """
    try:
        host = ABCPetHost.objects.get(user=request.user, aprobado=True)
    except ABCPetHost.DoesNotExist:
        messages.error(request, 'No tienes un perfil de host aprobado.')
        return redirect('register_host')
    
    context = {
        'host': host,
        'user': request.user,
    }
    
    return render(request, 'host_registration/host_dashboard.html', context)
