"""
Host Forms Module
================

Formularios para el sistema de registro de hosts ABCPet.
"""

from django import forms
from django.core.validators import MaxValueValidator, MinValueValidator
from django.core.exceptions import ValidationError
from django.utils.safestring import mark_safe

from abcpet_app.models import ABCPetHost, UserProfile
from ..utils.validators import (
    validate_host_name,
    validate_host_email,
    validate_host_phone,
    validate_host_address,
    validate_price,
    validate_description,
    validate_image_file,
    HostFormValidator
)
from ..utils.helpers import get_available_comunas, format_price


class BaseHostForm(forms.ModelForm):
    """Formulario base para hosts con validaciones comunes"""
    
    class Meta:
        model = ABCPetHost
        exclude = ['user', 'aprobado', 'fecha_registro']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.add_form_classes()
        self.add_help_texts()
    
    def add_form_classes(self):
        """Agregar clases CSS a todos los campos"""
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs['class'] = 'form-control'
            elif isinstance(field.widget, forms.NumberInput):
                field.widget.attrs['class'] = 'form-control pricing-input'
            else:
                field.widget.attrs['class'] = 'form-control'
    
    def add_help_texts(self):
        """Agregar textos de ayuda personalizados"""
        help_texts = {
            'nombre_host': 'Nombre que aparecerá en tu perfil público',
            'email_host': 'Email para recibir notificaciones de reservas',
            'telefono_host': 'Número de contacto (formato chileno)',
            'direccion': 'Dirección completa donde ofreces los servicios',
            'descripcion_host': 'Describe tu experiencia y lo que hace especial tu servicio'
        }
        
        for field_name, help_text in help_texts.items():
            if field_name in self.fields:
                self.fields[field_name].help_text = help_text


class ABCPetHostForm(BaseHostForm):
    """Formulario principal completo para registro de hosts"""
    
    DIAS_SEMANA_OPCIONES = [
        ('Lunes', 'Lunes'),
        ('Martes', 'Martes'),
        ('Miércoles', 'Miércoles'),
        ('Jueves', 'Jueves'),
        ('Viernes', 'Viernes'),
        ('Sábado', 'Sábado'),
        ('Domingo', 'Domingo'),
    ]

    TIPOS_MASCOTAS_OPCIONES = [
        ('perro_pequeno', 'Perro pequeño (0-7 Kg)'),
        ('perro_mediano', 'Perro mediano (7-15 Kg)'),
        ('perro_grande', 'Perro grande (15-45 Kg)'),
        ('perro_gigante', 'Perro gigante (más de 46 Kg)'),
        ('gato', 'Gato'),
    ]

    TIPO_VIVIENDA_OPCIONES = [
        ('Casa', 'Casa'),
        ('Departamento', 'Departamento'),
        ('Parcela o sitio', 'Parcela o sitio'),
    ]

    TIPO_JARDIN_OPCIONES = [
        ('Patio cercado', 'Patio cercado'),
        ('Patio sin cerca', 'Patio sin cerca'),
        ('Sin patio', 'Sin patio'),
    ]

    POLITICA_CANCELACION_OPCIONES = [
        ('Mismo día', 'Mismo día'),
        ('Un día', 'Un día'),
        ('Tres días', 'Tres días'),
        ('Siete días', 'Siete días'),
    ]

    # Campos personalizados
    tipos_mascotas = forms.MultipleChoiceField(
        choices=TIPOS_MASCOTAS_OPCIONES,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False,
        help_text="Selecciona los tipos de mascotas que aceptas"
    )
    
    tipo_vivienda = forms.ChoiceField(
        choices=TIPO_VIVIENDA_OPCIONES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    tipo_jardin = forms.ChoiceField(
        choices=TIPO_JARDIN_OPCIONES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    politica_cancelacion = forms.ChoiceField(
        choices=POLITICA_CANCELACION_OPCIONES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    # Campo para verificación destacada
    desea_verificacion = forms.BooleanField(
        required=False,
        label="¿Desea verificación profesional?",
        help_text="Verificación en terreno por veterinario ($50.000) - Destacará su perfil en la plataforma",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    class Meta(BaseHostForm.Meta):
        widgets = {
            # Información básica
            'nombre_host': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Tu nombre completo'
            }),
            'email_host': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'tu@email.com'
            }),
            'telefono_host': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56912345678'
            }),
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Av. Las Condes 1234, Depto 501'
            }),
            
            # Descripción
            'descripcion_host': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Cuéntanos sobre tu experiencia con mascotas y qué hace especial tu servicio...'
            }),
            'titular_atractivo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Amante de los animales con experiencia comprobada'
            }),
            
            # Experiencia
            'anos_experiencia': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '5'
            }),
            'experiencia_cuidado_mascotas': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe tu experiencia cuidando mascotas, certificaciones, cursos, etc.'
            }),
            'rutina_diaria': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describe tu rutina diaria típica...'
            }),
            
            # Precios de hotel por día
            'hotel_precio_lunes': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$30.000'
            }),
            'hotel_precio_martes': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$30.000'
            }),
            'hotel_precio_miercoles': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$30.000'
            }),
            'hotel_precio_jueves': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$30.000'
            }),
            'hotel_precio_viernes': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$35.000'
            }),
            'hotel_precio_sabado': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$35.000'
            }),
            'hotel_precio_domingo': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$35.000'
            }),
            
            # Tarifas generales
            'hotel_tarifa_noche': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '10000', 'max': '50000',
                'placeholder': '$30.000'
            }),
            
            # Paseos
            'paseo_tarifa_manana': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '4000', 'max': '8000',
                'placeholder': '$6.000'
            }),
            'paseo_tarifa_tarde': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '4000', 'max': '8000',
                'placeholder': '$6.000'
            }),
            'paseo_tarifa_noche': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '4000', 'max': '8000',
                'placeholder': '$6.000'
            }),
            
            # Cuidado en casa
            'casa_tarifa_visita_corta': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '6000', 'max': '10000',
                'placeholder': '$8.000'
            }),
            'casa_tarifa_bloque_tiempo': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '12000', 'max': '18000',
                'placeholder': '$15.000'
            }),
            'casa_tarifa_noche_completa': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '25000', 'max': '40000',
                'placeholder': '$32.000'
            }),
            
            # Guardería
            'guarderia_dia_completo': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '18000', 'max': '35000',
                'placeholder': '$25.000'
            }),
            'guarderia_medio_dia': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '12000', 'max': '20000',
                'placeholder': '$15.000'
            }),
            
            # Configuraciones específicas
            'maximo_mascotas_simultaneas': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1', 'max': '10',
                'placeholder': '2'
            }),
            'cantidad_paseos_incluidos': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1', 'max': '5',
                'placeholder': '2'
            }),
            'valor_paseo_adicional': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '3000', 'max': '8000',
                'placeholder': '$5.000'
            }),
            'valor_bano_cepillado': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'min': '5000', 'max': '15000',
                'placeholder': '$8.000'
            }),
            
            # Información de vivienda
            'veterinaria_referencia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Veterinaria San Patricio, Las Condes'
            }),
            'piso_departamento': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1', 'max': '50'
            }),
            'altura_cerco': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '100', 'max': '300',
                'placeholder': '180'
            }),
            
            # Checkboxes para días de hotel
            'hotel_lunes': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hotel_martes': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hotel_miercoles': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hotel_jueves': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hotel_viernes': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hotel_sabado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hotel_domingo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            
            # Checkboxes para certificaciones
            'conocimientos_adiestramiento': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'certificaciones_veterinarias': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean(self):
        """Validación completa del formulario"""
        cleaned_data = super().clean()
        
        # Usar el validador personalizado
        validator = HostFormValidator(cleaned_data)
        is_valid, errors = validator.validate_all()
        
        if not is_valid:
            for field, error in errors.items():
                self.add_error(field, error)
        
        return cleaned_data
    
    def clean_nombre_host(self):
        """Validar nombre del host"""
        nombre = self.cleaned_data.get('nombre_host')
        is_valid, message = validate_host_name(nombre)
        if not is_valid:
            raise ValidationError(message)
        return nombre
    
    def clean_email_host(self):
        """Validar email del host"""
        email = self.cleaned_data.get('email_host')
        is_valid, message = validate_host_email(email)
        if not is_valid:
            raise ValidationError(message)
        return email
    
    def clean_telefono_host(self):
        """Validar teléfono del host"""
        telefono = self.cleaned_data.get('telefono_host')
        is_valid, message = validate_host_phone(telefono)
        if not is_valid:
            raise ValidationError(message)
        return telefono
    
    def clean_direccion(self):
        """Validar dirección del host"""
        direccion = self.cleaned_data.get('direccion')
        is_valid, message = validate_host_address(direccion)
        if not is_valid:
            raise ValidationError(message)
        return direccion
    
    def clean_descripcion_host(self):
        """Validar descripción del host"""
        descripcion = self.cleaned_data.get('descripcion_host')
        is_valid, message = validate_description(descripcion)
        if not is_valid:
            raise ValidationError(message)
        return descripcion


class HostStep1Form(forms.ModelForm):
    """Formulario para el paso 1: Información básica"""
    
    class Meta:
        model = ABCPetHost
        fields = [
            'nombre_host', 'email_host', 'telefono_host', 
            'direccion', 'comuna_host', 'titular_atractivo'
        ]
        widgets = {
            'nombre_host': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Tu nombre completo'
            }),
            'email_host': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'tu@email.com'
            }),
            'telefono_host': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56912345678'
            }),
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Av. Las Condes 1234'
            }),
            'titular_atractivo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Amante de los animales con experiencia'
            }),
        }


class HostStep2Form(forms.ModelForm):
    """Formulario para el paso 2: Servicios y precios"""
    
    class Meta:
        model = ABCPetHost
        fields = [
            'servicios_hotel', 'hotel_tarifa_noche',
            'servicios_paseo', 'paseo_tarifa_manana',
            'servicios_casa', 'casa_tarifa_noche_completa',
            'servicios_guarderia', 'guarderia_dia_completo'
        ]
        widgets = {
            'hotel_tarifa_noche': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'placeholder': '$30.000'
            }),
            'paseo_tarifa_manana': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'placeholder': '$6.000'
            }),
            'casa_tarifa_noche_completa': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'placeholder': '$32.000'
            }),
            'guarderia_dia_completo': forms.NumberInput(attrs={
                'class': 'form-control pricing-input',
                'placeholder': '$25.000'
            }),
        }


class HostStep3Form(forms.ModelForm):
    """Formulario para el paso 3: Fotos y finalización"""
    
    class Meta:
        model = ABCPetHost
        fields = [
            'foto_perfil_host', 'foto_casa_1', 'foto_casa_2',
            'descripcion_host', 'experiencia_cuidado_mascotas'
        ]
        widgets = {
            'descripcion_host': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Cuéntanos sobre tu experiencia...'
            }),
            'experiencia_cuidado_mascotas': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe tu experiencia...'
            }),
        }


class HostQuickRegisterForm(forms.ModelForm):
    """Formulario simplificado para registro rápido"""
    
    class Meta:
        model = ABCPetHost
        fields = [
            'nombre_host', 'email_host', 'telefono_host',
            'direccion', 'comuna_host', 'descripcion_host',
            'servicios_hotel', 'hotel_tarifa_noche',
            'servicios_paseo', 'paseo_tarifa_manana'
        ]
        widgets = {
            'nombre_host': forms.TextInput(attrs={'class': 'form-control'}),
            'email_host': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono_host': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion_host': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'hotel_tarifa_noche': forms.NumberInput(attrs={'class': 'form-control'}),
            'paseo_tarifa_manana': forms.NumberInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Hacer algunos campos opcionales para registro rápido
        self.fields['servicios_hotel'].required = False
        self.fields['servicios_paseo'].required = False
