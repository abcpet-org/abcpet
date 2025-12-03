"""
Base Views Module
================

Contiene las vistas base y mixins para el sistema de registro de hosts.
"""

from django.views.generic import CreateView, UpdateView, DetailView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy

from abcpet_app.models import ABCPetHost, UserProfile


class BaseHostView(LoginRequiredMixin, CreateView):
    """Vista base para operaciones relacionadas con hosts"""
    
    model = ABCPetHost
    login_url = 'login'
    
    def get_user_profile(self):
        """Obtiene el perfil del usuario actual"""
        try:
            return UserProfile.objects.get(user=self.request.user)
        except UserProfile.DoesNotExist:
            return None
    
    def dispatch(self, request, *args, **kwargs):
        """Verificar que el usuario tenga perfil antes de continuar"""
        if not self.get_user_profile():
            messages.error(request, 'Debe completar su perfil antes de registrarse como host.')
            return redirect('edit_profile')
        
        # Verificar si ya tiene un host registrado
        existing_host = ABCPetHost.objects.filter(user=request.user).first()
        if existing_host and self.__class__.__name__ == 'HostRegistrationView':
            return redirect('register_host_success')
        
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        """Asignar el usuario al host antes de guardar"""
        form.instance.user = self.request.user
        return super().form_valid(form)


class HostListView(LoginRequiredMixin, ListView):
    """Vista base para listar hosts"""
    
    model = ABCPetHost
    context_object_name = 'hosts'
    paginate_by = 10
    
    def get_queryset(self):
        """Filtrar solo hosts aprobados por defecto"""
        return ABCPetHost.objects.filter(aprobado=True)


class HostDetailView(LoginRequiredMixin, DetailView):
    """Vista base para mostrar detalles de host"""
    
    model = ABCPetHost
    context_object_name = 'host'
    
    def get_queryset(self):
        """Solo mostrar hosts aprobados"""
        return ABCPetHost.objects.filter(aprobado=True)


class HostUpdateView(LoginRequiredMixin, UpdateView):
    """Vista base para actualizar hosts"""
    
    model = ABCPetHost
    
    def get_queryset(self):
        """Solo permitir editar hosts propios"""
        return ABCPetHost.objects.filter(user=self.request.user)
    
    def form_valid(self, form):
        messages.success(self.request, 'Perfil actualizado exitosamente.')
        return super().form_valid(form)
