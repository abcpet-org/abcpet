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
    # Removemos el campo de archivos múltiples por ahora
    # Se puede agregar después del setup inicial
    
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
                'placeholder': 'Describe brevemente tu problema',
                'required': True
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'maxlength': 2000,
                'placeholder': 'Describe tu problema con el mayor detalle posible. Incluye pasos para reproducir el error si aplica.',
                'required': True
            }),
            'notificaciones_email': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'checked': True
            })
        }
        labels = {
            'categoria': 'Categoría *',
            'prioridad': 'Prioridad *',
            'asunto': 'Asunto *',
            'descripcion': 'Descripción detallada *',
            'notificaciones_email': 'Recibir notificaciones por email'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo mostrar categorías activas
        self.fields['categoria'].queryset = CategoriaTicket.objects.filter(activa=True)
        
        # Personalizar etiquetas de prioridad con colores
        prioridades = PrioridadTicket.objects.all()
        choices = [(p.id, p.get_nombre_display()) for p in prioridades]
        self.fields['prioridad'].choices = [('', 'Selecciona prioridad')] + choices
    
    def clean_asunto(self):
        asunto = self.cleaned_data.get('asunto', '').strip()
        if len(asunto) < 10:
            raise ValidationError('El asunto debe tener al menos 10 caracteres.')
        return asunto
    
    def clean_descripcion(self):
        descripcion = self.cleaned_data.get('descripcion', '').strip()
        if len(descripcion) < 20:
            raise ValidationError('La descripción debe tener al menos 20 caracteres.')
        return descripcion
    
    def clean_archivos(self):
        archivos = self.files.getlist('archivos')
        
        if len(archivos) > 5:
            raise ValidationError('Máximo 5 archivos permitidos.')
        
        for archivo in archivos:
            # Validar tamaño (5MB máximo)
            if archivo.size > 5 * 1024 * 1024:
                raise ValidationError(f'El archivo {archivo.name} es demasiado grande. Máximo 5MB.')
            
            # Validar extensión
            nombre, extension = os.path.splitext(archivo.name.lower())
            extensiones_permitidas = ['.jpg', '.jpeg', '.png', '.pdf', '.doc', '.docx']
            
            if extension not in extensiones_permitidas:
                raise ValidationError(f'Tipo de archivo no permitido: {extension}')
        
        return archivos

class ResponderTicketForm(forms.ModelForm):
    archivos = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'multiple': True,
            'class': 'form-control-file',
            'accept': '.pdf,.jpg,.jpeg,.png,.gif,.doc,.docx,.txt'
        }),
        help_text='Opcional: adjuntar archivos adicionales'
    )
    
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
        contenido = self.cleaned_data.get('contenido', '').strip()
        if len(contenido) < 5:
            raise ValidationError('La respuesta debe tener al menos 5 caracteres.')
        return contenido

class ResponderTicketAgenteForm(forms.ModelForm):
    cambiar_estado = forms.ModelChoiceField(
        queryset=EstadoTicket.objects.all(),
        required=False,
        empty_label="Mantener estado actual",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    cambiar_prioridad = forms.ModelChoiceField(
        queryset=PrioridadTicket.objects.all(),
        required=False,
        empty_label="Mantener prioridad actual",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    asignar_a = forms.ModelChoiceField(
        queryset=User.objects.filter(is_staff=True),
        required=False,
        empty_label="Sin asignar",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    archivos = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'multiple': True,
            'accept': 'image/*,.pdf,.doc,.docx',
            'class': 'form-control'
        })
    )
    
    class Meta:
        model = RespuestaTicket
        fields = ['contenido', 'es_privada']
        widgets = {
            'contenido': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Respuesta al usuario...',
                'required': True
            }),
            'es_privada': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'contenido': 'Respuesta *',
            'es_privada': 'Nota interna (solo visible para el equipo)'
        }

class ConfiguracionSoporteForm(forms.ModelForm):
    dias_contacto_choices = [
        ('1', 'Lunes'),
        ('2', 'Martes'),
        ('3', 'Miércoles'),
        ('4', 'Jueves'),
        ('5', 'Viernes'),
        ('6', 'Sábado'),
        ('7', 'Domingo'),
    ]
    
    dias_contacto_list = forms.MultipleChoiceField(
        choices=dias_contacto_choices,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False,
        label='Días de contacto preferidos'
    )
    
    class Meta:
        model = ConfiguracionSoporte
        fields = [
            'email_nuevo_ticket', 'email_respuesta_agente', 'email_cambio_estado',
            'email_ticket_resuelto', 'email_recordatorio',
            'push_urgente', 'push_todas_respuestas',
            'sms_emergencia', 'telefono_sms',
            'hora_inicio_contacto', 'hora_fin_contacto',
            'idioma_soporte'
        ]
        widgets = {
            # Notificaciones Email
            'email_nuevo_ticket': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_respuesta_agente': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_cambio_estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_ticket_resuelto': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_recordatorio': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            
            # Notificaciones Push
            'push_urgente': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'push_todas_respuestas': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            
            # SMS
            'sms_emergencia': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'telefono_sms': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56 9 1234 5678'
            }),
            
            # Horarios
            'hora_inicio_contacto': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'hora_fin_contacto': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            
            # Idioma
            'idioma_soporte': forms.Select(attrs={'class': 'form-control'})
        }
        labels = {
            'email_nuevo_ticket': 'Nuevo ticket creado',
            'email_respuesta_agente': 'Respuesta del agente',
            'email_cambio_estado': 'Cambio de estado',
            'email_ticket_resuelto': 'Ticket resuelto',
            'email_recordatorio': 'Recordatorios de seguimiento',
            'push_urgente': 'Respuestas urgentes',
            'push_todas_respuestas': 'Todas las respuestas',
            'sms_emergencia': 'Solo emergencias',
            'telefono_sms': 'Número de teléfono',
            'hora_inicio_contacto': 'Desde',
            'hora_fin_contacto': 'Hasta',
            'idioma_soporte': 'Idioma preferido'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Cargar días seleccionados
        if self.instance and self.instance.pk:
            dias_str = self.instance.dias_contacto or '1,2,3,4,5'
            self.fields['dias_contacto_list'].initial = dias_str.split(',')
        else:
            self.fields['dias_contacto_list'].initial = ['1', '2', '3', '4', '5']
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # Guardar días seleccionados como string
        dias_seleccionados = self.cleaned_data.get('dias_contacto_list', [])
        instance.dias_contacto = ','.join(dias_seleccionados)
        
        if commit:
            instance.save()
        return instance
    
    def clean_telefono_sms(self):
        telefono = self.cleaned_data.get('telefono_sms', '').strip()
        sms_habilitado = self.cleaned_data.get('sms_emergencia', False)
        
        if sms_habilitado and not telefono:
            raise ValidationError('Debes proporcionar un número de teléfono para recibir SMS.')
        
        if telefono:
            # Validar formato básico de teléfono chileno
            import re
            if not re.match(r'^\+56\s?[9]\s?\d{4}\s?\d{4}$', telefono):
                raise ValidationError('Formato de teléfono inválido. Usa: +56 9 1234 5678')
        
        return telefono

class FiltroTicketsForm(forms.Form):
    ESTADOS_CHOICES = [('', 'Todos los estados')] + list(EstadoTicket.ESTADOS)
    PRIORIDADES_CHOICES = [('', 'Todas las prioridades')] + list(PrioridadTicket.COLORES)
    
    busqueda = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por asunto o descripción...'
        })
    )
    
    estado = forms.ChoiceField(
        choices=ESTADOS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    categoria = forms.ModelChoiceField(
        queryset=CategoriaTicket.objects.filter(activa=True),
        empty_label="Todas las categorías",
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    prioridad = forms.ChoiceField(
        choices=PRIORIDADES_CHOICES,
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
    calificacion = forms.ChoiceField(
        choices=[(i, f'{i} estrella{"s" if i > 1 else ""}') for i in range(1, 6)],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Calificación'
    )
    
    comentario = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Comparte tu experiencia para ayudarnos a mejorar... (opcional)'
        }),
        label='Comentarios adicionales'
    )
    
    def clean_calificacion(self):
        calificacion = self.cleaned_data.get('calificacion')
        try:
            calificacion = int(calificacion)
            if calificacion < 1 or calificacion > 5:
                raise ValidationError('La calificación debe estar entre 1 y 5.')
        except (ValueError, TypeError):
            raise ValidationError('Calificación inválida.')
        return calificacion

class BusquedaTicketsForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar tickets...',
            'autocomplete': 'off'
        })
    )
    
    def clean_q(self):
        query = self.cleaned_data.get('q', '').strip()
        if len(query) > 0 and len(query) < 3:
            raise ValidationError('La búsqueda debe tener al menos 3 caracteres.')
        return query
