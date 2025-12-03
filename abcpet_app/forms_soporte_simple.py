from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.utils import timezone
from .models_soporte import (
    Ticket, RespuestaTicket, ConfiguracionSoporte, 
    CategoriaTicket, PrioridadTicket, EstadoTicket,
    ArchivoTicket
)
import os

class CrearTicketForm(forms.ModelForm):
    """Formulario simplificado para crear tickets"""
    
    class Meta:
        model = Ticket
        fields = ['categoria', 'prioridad', 'asunto', 'descripcion', 'notificaciones_email']
        widgets = {
            'categoria': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'prioridad': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'asunto': forms.TextInput(attrs={
                'class': 'form-control',
                'maxlength': 200,
                'placeholder': 'Describe brevemente tu consulta...',
                'required': True
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'maxlength': 2000,
                'placeholder': 'Describe detalladamente tu consulta o problema...',
                'required': True
            }),
            'notificaciones_email': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'checked': True
            })
        }
        labels = {
            'categoria': 'Categoría',
            'prioridad': 'Prioridad',
            'asunto': 'Asunto',
            'descripcion': 'Descripción',
            'notificaciones_email': 'Recibir notificaciones por email'
        }

    def clean_asunto(self):
        asunto = self.cleaned_data.get('asunto')
        if len(asunto) < 10:
            raise ValidationError('El asunto debe tener al menos 10 caracteres.')
        return asunto

    def clean_descripcion(self):
        descripcion = self.cleaned_data.get('descripcion')
        if len(descripcion) < 20:
            raise ValidationError('La descripción debe tener al menos 20 caracteres.')
        return descripcion

class ResponderTicketForm(forms.ModelForm):
    """Formulario simplificado para responder tickets"""
    
    class Meta:
        model = RespuestaTicket
        fields = ['contenido']
        widgets = {
            'contenido': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'maxlength': 1000,
                'placeholder': 'Escribe tu respuesta aquí...',
                'required': True
            })
        }
        labels = {
            'contenido': 'Respuesta'
        }

    def clean_contenido(self):
        contenido = self.cleaned_data.get('contenido')
        if len(contenido) < 10:
            raise ValidationError('La respuesta debe tener al menos 10 caracteres.')
        return contenido

class ConfiguracionSoporteForm(forms.ModelForm):
    """Formulario para configuración de notificaciones de soporte"""
    
    class Meta:
        model = ConfiguracionSoporte
        fields = [
            'email_nuevo_ticket', 'email_respuesta_agente', 'email_cambio_estado',
            'email_ticket_resuelto', 'email_recordatorio', 'push_urgente',
            'push_todas_respuestas', 'sms_emergencia', 'telefono_sms',
            'hora_inicio_contacto', 'hora_fin_contacto', 'dias_contacto', 'idioma_soporte'
        ]
        widgets = {
            'email_nuevo_ticket': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_respuesta_agente': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_cambio_estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_ticket_resuelto': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_recordatorio': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'push_urgente': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'push_todas_respuestas': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'sms_emergencia': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'telefono_sms': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56912345678'
            }),
            'dias_contacto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 1,2,3,4,5 (Lun-Vie)'
            }),
            'hora_inicio_contacto': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'hora_fin_contacto': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'idioma_soporte': forms.Select(attrs={'class': 'form-control'})
        }
        labels = {
            'email_nuevo_ticket': 'Nuevo ticket creado',
            'email_respuesta_agente': 'Respuesta del agente',
            'email_cambio_estado': 'Cambio de estado',
            'email_ticket_resuelto': 'Ticket resuelto',
            'email_recordatorio': 'Recordatorios',
            'push_urgente': 'Notificaciones push urgentes',
            'push_todas_respuestas': 'Push para todas las respuestas',
            'sms_emergencia': 'SMS en emergencias',
            'telefono_sms': 'Teléfono para SMS',
            'dias_contacto': 'Días de contacto',
            'hora_inicio_contacto': 'Horario inicio',
            'hora_fin_contacto': 'Horario fin',
            'idioma_soporte': 'Idioma de soporte'
        }

class FiltroTicketsForm(forms.Form):
    """Formulario para filtrar tickets"""
    
    ESTADO_CHOICES = [
        ('', 'Todos los estados'),
        ('abierto', 'Abierto'),
        ('en_proceso', 'En Proceso'),
        ('esperando_respuesta', 'Esperando Respuesta'),
        ('resuelto', 'Resuelto'),
        ('cerrado', 'Cerrado')
    ]
    
    PRIORIDAD_CHOICES = [
        ('', 'Todas las prioridades'),
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
        ('urgente', 'Urgente')
    ]
    
    busqueda = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por asunto, descripción o número...'
        })
    )
    
    estado = forms.ChoiceField(
        choices=ESTADO_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    categoria = forms.ModelChoiceField(
        queryset=CategoriaTicket.objects.filter(activa=True),
        required=False,
        empty_label="Todas las categorías",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    prioridad = forms.ChoiceField(
        choices=PRIORIDAD_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    fecha_desde = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    fecha_hasta = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )

class CalificarSoporteForm(forms.Form):
    """Formulario para calificar el soporte recibido"""
    
    CALIFICACION_CHOICES = [
        (1, '1 - Muy malo'),
        (2, '2 - Malo'),
        (3, '3 - Regular'),
        (4, '4 - Bueno'),
        (5, '5 - Excelente')
    ]
    
    calificacion = forms.ChoiceField(
        choices=CALIFICACION_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True
    )
    
    comentario = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Comentario opcional sobre tu experiencia...'
        })
    )

class BusquedaTicketsForm(forms.Form):
    """Formulario avanzado de búsqueda de tickets"""
    
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar tickets...'
        })
    )
