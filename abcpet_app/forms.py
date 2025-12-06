import re
from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import User
from django.utils.safestring import mark_safe
from .models import UserProfile, CedulaChilena

from .models import UserPayment
from .models import Mascota
from multiupload.fields import MultiFileField
from .models import MascotaFoto
from django import forms
from django.utils.translation import gettext as _
from .models import ABCPetHost
from django.core.validators import MaxValueValidator, MinValueValidator
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from abcpet_app.models import CustomUser
from .models import CustomUser
from django.core.exceptions import ValidationError
from .models import HostImage
from .models import ABCPetHost
from django.contrib.auth.forms import PasswordChangeForm
from django import forms
from .models import CustomUser





User = get_user_model()

class CustomLoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

    def clean_username(self):
        email = self.cleaned_data['username']
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError("No existe un usuario con este correo electrónico.")
        return email
    








# Definición de la función para determinar el tipo de tarjeta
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



class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=False)  # Cambia a False
    first_name = forms.CharField(max_length=150, required=False, label="Nombre")  # Cambia a False

    class Meta:
        model = CustomUser
        fields = ("first_name", "username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        initial_email = kwargs.pop('initial_email', None)
        super(CustomUserCreationForm, self).__init__(*args, **kwargs)

        # Establecer el valor inicial del campo de correo electrónico
        if initial_email:
            self.fields['email'].initial = initial_email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        if commit:
            user.save()
        return user
    
    def __init__(self, *args, **kwargs):
        super(CustomUserCreationForm, self).__init__(*args, **kwargs)
        self.fields['username'].required = False  # Establecer 'username' como no requerido
    
    def clean_password1(self):
        password1 = self.cleaned_data.get("password1")
        if not any(char.isupper() for char in password1):
            raise ValidationError("La contraseña debe contener al menos una letra mayúscula.")
        return password1
    
    
class CustomUserStep4Form(forms.Form):
    username = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'placeholder': 'Ingrese su nombre de usuario'}))
    first_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'placeholder': 'Ingrese su nombre'}))
    last_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'placeholder': 'Ingrese su apellido'}))
    







class HiddenCardNumberInput(forms.widgets.TextInput):
    def render(self, name, value, attrs=None, renderer=None):
        if value:
            value = '*' * (len(value) - 4) + value[-4:]
        return super().render(name, value, attrs, renderer)

class UserPaymentForm(forms.ModelForm):
    class Meta:
        model = UserPayment
        fields = ['card_number', 'cvc', 'expiration_date']
        widgets = {
            'card_number': HiddenCardNumberInput(),
        }

    def clean_card_number(self):
        card_number = self.cleaned_data['card_number']

        # Verifica si el número de tarjeta es válido y determina el tipo
        card_type = self.determine_card_type(card_number)

        if card_type == 'Desconocido':
            raise forms.ValidationError('No pudimos determinar el tipo de su tarjeta. Por favor, verifique y vuelva a intentar.')

        if card_type not in ['Visa', 'Mastercard']:
            raise forms.ValidationError('Solo se aceptan tarjetas Visa o Mastercard.')

        return card_number

    def determine_card_type(self, card_number):
        # Utiliza un patrón para determinar el tipo de tarjeta
        visa_pattern = re.compile(r'^4[0-9]{12}(?:[0-9]{3})?$')
        mastercard_pattern = re.compile(r'^5[1-5][0-9]{14}$')

        if visa_pattern.match(card_number):
            return 'Visa'
        elif mastercard_pattern.match(card_number):
            return 'Mastercard'
        else:
            return 'Desconocido'
        
        
        
        
class PromoCodeForm(forms.Form):
    promo_code = forms.CharField(max_length=50)
    
#override de cambios para form edit_profile. (insertado)




class PrivacySettingsForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['data_sharing_enabled', 'service_related_settings']
        labels = {
            'data_sharing_enabled': 'Habilitar Compartir Datos',
            'service_related_settings': 'Configuración de Servicios Relacionados',
        }
        widgets = {
            'service_related_settings': forms.Textarea(attrs={'rows': 4}),
        }
        
        
        
from django import forms
from .models import Mascota
from multiupload.fields import MultiFileField

class MascotaForm(forms.ModelForm):
    galeria_fotos = MultiFileField(min_num=0, max_num=6, max_file_size=1024 * 1024 * 5, required=False)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consume_medicacion'].widget.attrs.update({'class': 'consume-medicacion-checkbox', 'style': 'transform: scale(1.5);'})

    class Meta:
        model = Mascota
        fields = [
            'nombre_mascota',
            'tipo_mascota',
            'raza',
            'peso',
            'edad',
            'sexo',
            'con_microchip',
            'esterilizado_castrado',
            'amigable_con_ninos',
            'amigable_con_perros',
            'fecha_adopcion_nacimiento',
            'sobre_tu_mascota',
            'nivel_energia',
            'horario_alimentacion',
            'puede_dejar_solo',
            'medicamentos',
            'detalles_medicacion',
            'algo_mas_ninera_deba_saber',
            'informacion_veterinaria',
            'proveedor_seguro_mascotas',
            'consume_medicacion',
        ]

        widgets = {
            'fecha_adopcion_nacimiento': forms.DateInput(attrs={'type': 'date', 'placeholder': 'DD-MM-YYYY'}),
            'raza': forms.Select(attrs={'data-tipo-mascota-url': '/obtener_razas/'}),
            'informacion_veterinaria': forms.TextInput(attrs={'placeholder': 'Ingrese los datos de su veterinaria'}),
            'proveedor_seguro_mascotas': forms.TextInput(attrs={'placeholder': 'Si su mascota tiene un seguro, ingrese el nombre de la compañía'}),
            'sobre_tu_mascota': forms.Textarea(attrs={'style': 'height: 100px; width: 100%;', 'placeholder': 'Escribe una breve descripción sobre tu mascota, ayudara en tus reservaciones con Super Amigos.'}),
            'algo_mas_ninera_deba_saber': forms.Textarea(attrs={'style': 'height: 100px; width: 100%;', 'placeholder': 'Por favor, proporciona cualquier información adicional que la sitter debería saber, como la alimentación, las rutinas, las alergias, etc.'}),
            'detalles_medicacion': forms.Textarea(attrs={'style': 'height: 100px; width: 100%;'}),      
        }  
        
  

    def save(self, commit=True):
        mascota = super(MascotaForm, self).save(commit=False)

        # Resto del código...

        # Crea instancias de MascotaFoto para cada archivo cargado
        for uploaded_file in self.files.getlist('file'):
            MascotaFoto.objects.create(mascota=mascota, imagen=uploaded_file)

        if commit:
            mascota.save()

        return mascota
    
    
    
    
    
    class MascotaNombreForm(forms.Form):
        nombre_mascota = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-input'})
    )
        
    
    
class MultipleFileInput(forms.ClearableFileInput):
    template_name = 'django/forms/widgets/clearable_file_input.html'

    def __init__(self, attrs=None):
        super().__init__(attrs)
        self.attrs['multiple'] = True

    def format_value(self, value):
        """
        Return an HTML snippet for rendering.
        """
        if not value:
            return ''
        return mark_safe(self.template_with_initial.format(
            initial=self.initial_text,
            input=self.html_input_text,
            clear_template=self.clear_template,
            value=', '.join(str(item) for item in value),
        ))
    
    


class ABCPetHostForm(forms.ModelForm):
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

    tipos_mascotas = forms.MultipleChoiceField(
        choices=TIPOS_MASCOTAS_OPCIONES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text="Selecciona los tipos de mascotas que aceptas"
    )
    tipo_vivienda = forms.ChoiceField(choices=TIPO_VIVIENDA_OPCIONES)
    tipo_jardin = forms.ChoiceField(choices=TIPO_JARDIN_OPCIONES)
    politica_cancelacion = forms.ChoiceField(choices=POLITICA_CANCELACION_OPCIONES)

    # Campo para verificación destacada
    desea_verificacion = forms.BooleanField(
        required=False,
        label="¿Desea verificación profesional?",
        help_text="Verificación en terreno por veterinario ($50.000) - Destacará su perfil en la plataforma. Si acepta, será contactado para programar la visita del experto."
    )

    # Utilizamos MultipleFileInput para permitir la carga de múltiples archivos (campo legacy)
    album_host_images = forms.ImageField(widget=MultipleFileInput(), required=False)
    

    class Meta:
        model = ABCPetHost
        fields = '__all__'
        exclude = ['user', 'aprobado']
        widgets = {
            'expectativas_casa': forms.Textarea(attrs={
                'rows': 6, 
                'class': 'form-control', 
                'placeholder': 'Describe cómo es tu propiedad para recibir animales: espacios disponibles, medidas de seguridad, ambiente familiar, etc.'
            }),
            'experiencia_cuidado_mascotas': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'rutina_diaria': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            
            # Widgets para días disponibles de hotel
            'hotel_lunes': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'hotel_martes': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'hotel_miercoles': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'hotel_jueves': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'hotel_viernes': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'hotel_sabado': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'hotel_domingo': forms.CheckboxInput(attrs={'class': 'form-control'}),
            
            # Widgets para tarifas de hotel por día individual - Rangos actualizados
            'hotel_precio_lunes': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '$30.000'}),
            'hotel_precio_martes': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '$30.000'}),
            'hotel_precio_miercoles': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '$30.000'}),
            'hotel_precio_jueves': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '$30.000'}),
            'hotel_precio_viernes': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '$35.000'}),
            'hotel_precio_sabado': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '$35.000'}),
            'hotel_precio_domingo': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '$35.000'}),
            
            # Nuevos widgets para tarifas dinámicas con valores sugeridos
            'hotel_tarifa_noche': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '10000', 'max': '50000', 'placeholder': '30000'}),
            
            # Widgets para paseos - Nuevos horarios y rangos
            'paseo_tarifa_manana': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '4000', 'max': '8000', 'placeholder': '6000'}),
            'paseo_tarifa_tarde': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '4000', 'max': '8000', 'placeholder': '6000'}),
            'paseo_tarifa_noche': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '4000', 'max': '8000', 'placeholder': '6000'}),
            
            # Widgets para cuidado en casa - Nuevos tipos de servicio
            'casa_tarifa_visita_corta': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '6000', 'max': '10000', 'placeholder': '8000'}),
            'casa_tarifa_bloque_tiempo': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '12000', 'max': '18000', 'placeholder': '15000'}),
            'casa_tarifa_noche_completa': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '25000', 'max': '40000', 'placeholder': '32000'}),
            
            # Widgets para guardería - Nuevos tipos de jornada
            'guarderia_dia_completo': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '18000', 'max': '35000', 'placeholder': '25000'}),
            'guarderia_medio_dia': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '12000', 'max': '20000', 'placeholder': '15000'}),
            
            # Widgets para configuraciones específicas de hotel
            'maximo_mascotas_simultaneas': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '10', 'placeholder': '2'}),
            'cantidad_paseos_incluidos': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '5', 'placeholder': '2'}),
            'valor_paseo_adicional': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '3000', 'max': '8000', 'placeholder': '5000'}),
            'valor_bano_cepillado': forms.NumberInput(attrs={'class': 'pricing-input', 'min': '5000', 'max': '15000', 'placeholder': '8000'}),
            'veterinaria_referencia': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Veterinaria San Patricio, Las Condes'}),
            
            # Widgets para información específica de vivienda
            'piso_departamento': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '50'}),
            'altura_cerco': forms.NumberInput(attrs={'class': 'form-control', 'min': '100', 'max': '300', 'placeholder': '180'}),
            
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Av. Las Condes 1234, Depto 501'}),
            'titular_atractivo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Amante de los animales con experiencia comprobada'}),
            'anos_experiencia': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': '5'}),
            'experiencia_cuidado_mascotas': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe tu experiencia cuidando mascotas, certificaciones, cursos, etc.'}),
            'rutina_diaria': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe tu rutina diaria típica...'}),
            
            # Widgets para certificaciones
            'conocimientos_adiestramiento': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'certificaciones_veterinarias': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'otras_certificaciones': forms.CheckboxInput(attrs={'class': 'form-control'}),
            'certificado_adiestramiento': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
            'certificado_veterinario': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
            'otros_certificados': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
            
            # Widgets para álbum de fotos (campos individuales)
            'album_foto_1': forms.FileInput(attrs={
                'class': 'form-control photo-upload-input', 
                'accept': 'image/*',
                'data-label': 'Foto Principal - Área de mascotas'
            }),
            'album_foto_2': forms.FileInput(attrs={
                'class': 'form-control photo-upload-input', 
                'accept': 'image/*',
                'data-label': 'Entrada/Recibidor'
            }),
            'album_foto_3': forms.FileInput(attrs={
                'class': 'form-control photo-upload-input', 
                'accept': 'image/*',
                'data-label': 'Patio/Jardín'
            }),
            'album_foto_4': forms.FileInput(attrs={
                'class': 'form-control photo-upload-input', 
                'accept': 'image/*',
                'data-label': 'Área de Descanso'
            }),
            
            'maximo_clientes_por_dia': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'email_referencia1': forms.EmailInput(attrs={'class': 'form-control'}),
            'email_referencia2': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Cargar valores existentes para campos de selección múltiple
            if self.instance.tipos_mascotas:
                self.fields['tipos_mascotas'].initial = self.instance.tipos_mascotas.split(',')

    def clean(self):
        cleaned_data = super().clean()
        
        # Validar que las 4 fotos del álbum estén presentes
        required_photos = ['album_foto_1', 'album_foto_2', 'album_foto_3', 'album_foto_4']
        missing_photos = []
        
        for photo_field in required_photos:
            photo_file = cleaned_data.get(photo_field)
            # Si no se subió archivo y no existe uno previo en el modelo
            if not photo_file and (not self.instance.pk or not getattr(self.instance, photo_field)):
                missing_photos.append(photo_field)
        
        if missing_photos:
            photo_labels = {
                'album_foto_1': 'Foto Principal (área de mascotas)',
                'album_foto_2': 'Entrada/Recibidor',
                'album_foto_3': 'Patio/Jardín',
                'album_foto_4': 'Área de Descanso'
            }
            
            missing_labels = [photo_labels[field] for field in missing_photos]
            raise forms.ValidationError(
                f"Debes subir las 4 fotos obligatorias del álbum. Faltan: {', '.join(missing_labels)}"
            )
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # Convertir listas a cadenas separadas por comas
        if self.cleaned_data.get('tipos_mascotas'):
            instance.tipos_mascotas = ','.join(self.cleaned_data['tipos_mascotas'])
        else:
            # Si no hay tipos_mascotas seleccionados, dejar vacío
            instance.tipos_mascotas = ''
        
        if commit:
            instance.save()
        return instance

    def clean_tipos_mascotas(self):
        """
        Método personalizado para limpiar el campo tipos_mascotas
        Como el template usa checkboxes personalizados, podemos manejar casos especiales
        """
        tipos_mascotas = self.cleaned_data.get('tipos_mascotas', [])
        
        # Si llega como lista vacía, es válido (opcional)
        if not tipos_mascotas:
            return []
        
        # Validar que los valores sean válidos
        opciones_validas = [opcion[0] for opcion in self.TIPOS_MASCOTAS_OPCIONES]
        for tipo in tipos_mascotas:
            if tipo not in opciones_validas:
                raise forms.ValidationError(f"'{tipo}' no es una opción válida.")
        
        return tipos_mascotas

    def clean(self):
        cleaned_data = super().clean()
        
        # Validación para servicios activados
        if cleaned_data.get('servicio_hotel'):
            # Verificar que al menos un día esté seleccionado para hotel
            dias_hotel = [cleaned_data.get(f'hotel_{dia}') for dia in ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']]
            if not any(dias_hotel):
                raise forms.ValidationError("Si ofreces servicio de hotel, debes seleccionar al menos un día disponible.")
            
            # Verificar que cada día seleccionado tenga su precio correspondiente
            dias_nombres = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']
            for i, dia_activo in enumerate(dias_hotel):
                if dia_activo:  # Si el día está seleccionado
                    dia_nombre = dias_nombres[i]
                    precio_field = f'hotel_precio_{dia_nombre}'
                    precio = cleaned_data.get(precio_field)
                    
                    if not precio:
                        raise forms.ValidationError(f"Si ofreces servicio de hotel el {dia_nombre}, debes especificar el precio para ese día.")
                    
                    # Validación de rango de precios
                    if precio < 10000:
                        raise forms.ValidationError(f"El precio para {dia_nombre} debe ser mínimo $10,000 por noche (24 horas). Valor ingresado: ${precio:,}")
                    elif precio > 50000:
                        raise forms.ValidationError(f"El precio para {dia_nombre} no puede exceder $50,000 por noche (24 horas). Valor ingresado: ${precio:,}")
                    
                    # Sugerencia si está fuera del rango recomendado (no bloquea, solo advierte)
                    if precio < 25000 or precio > 35000:
                        # Esto se podría manejar con un warning, pero Django no tiene warnings nativos
                        # Se puede implementar con messages en la vista si es necesario
                        pass
            
            # Validación adicional para hotel_tarifa_noche (campo legacy)
            hotel_tarifa_noche = cleaned_data.get('hotel_tarifa_noche')
            if hotel_tarifa_noche:
                if hotel_tarifa_noche < 10000:
                    raise forms.ValidationError(f"La tarifa por noche debe ser mínimo $10,000. Valor ingresado: ${hotel_tarifa_noche:,}")
                elif hotel_tarifa_noche > 50000:
                    raise forms.ValidationError(f"La tarifa por noche no puede exceder $50,000. Valor ingresado: ${hotel_tarifa_noche:,}")
        
        if cleaned_data.get('servicio_paseo_mascota'):
            # Verificar días y tarifas para paseos
            dias_paseo = [cleaned_data.get(f'paseo_{dia}') for dia in ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']]
            if not any(dias_paseo):
                raise forms.ValidationError("Si ofreces servicio de paseos, debes seleccionar al menos un día disponible.")
            
            # Validar tarifas de paseo
            tarifas_paseo = [
                ('paseo_tarifa_manana', cleaned_data.get('paseo_tarifa_manana'), 'mañana'),
                ('paseo_tarifa_tarde', cleaned_data.get('paseo_tarifa_tarde'), 'tarde'),
                ('paseo_tarifa_noche', cleaned_data.get('paseo_tarifa_noche'), 'noche'),
            ]
            
            has_paseo_price = False
            for field_name, precio, horario in tarifas_paseo:
                if precio:
                    has_paseo_price = True
                    if precio < 4000:
                        raise forms.ValidationError(f"La tarifa de paseo para {horario} debe ser mínimo $4,000 por hora. Valor ingresado: ${precio:,}")
                    elif precio > 8000:
                        raise forms.ValidationError(f"La tarifa de paseo para {horario} no puede exceder $8,000 por hora. Valor ingresado: ${precio:,}")
            
            if not has_paseo_price:
                raise forms.ValidationError("Si ofreces servicio de paseos, debes especificar al menos una tarifa por horario.")
        
        if cleaned_data.get('servicio_en_casa_mascota'):
            # Verificar días y tarifas para cuidado en casa
            dias_casa = [cleaned_data.get(f'casa_{dia}') for dia in ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']]
            if not any(dias_casa):
                raise forms.ValidationError("Si ofreces servicio de cuidado en casa, debes seleccionar al menos un día disponible.")
            
            # Validar tarifas de cuidado en casa
            tarifas_casa = [
                ('casa_tarifa_visita_corta', cleaned_data.get('casa_tarifa_visita_corta'), 'visita corta (30-60 min)', 6000, 10000),
                ('casa_tarifa_bloque_tiempo', cleaned_data.get('casa_tarifa_bloque_tiempo'), 'bloque mañana/tarde (2-3 horas)', 12000, 18000),
                ('casa_tarifa_noche_completa', cleaned_data.get('casa_tarifa_noche_completa'), 'noche completa (8-12 horas)', 25000, 40000),
            ]
            
            has_casa_price = False
            for field_name, precio, tipo_servicio, min_val, max_val in tarifas_casa:
                if precio:
                    has_casa_price = True
                    if precio < min_val:
                        raise forms.ValidationError(f"La tarifa de {tipo_servicio} debe ser mínimo ${min_val:,}. Valor ingresado: ${precio:,}")
                    elif precio > max_val:
                        raise forms.ValidationError(f"La tarifa de {tipo_servicio} no puede exceder ${max_val:,}. Valor ingresado: ${precio:,}")
            
            if not has_casa_price:
                raise forms.ValidationError("Si ofreces servicio de cuidado en casa, debes especificar al menos una tarifa de servicio.")
        
        if cleaned_data.get('servicio_guarderia'):
            # Verificar días y tarifas para guardería (solo lunes a viernes)
            dias_guarderia = [cleaned_data.get(f'guarderia_{dia}') for dia in ['lunes', 'martes', 'miercoles', 'jueves', 'viernes']]
            if not any(dias_guarderia):
                raise forms.ValidationError("Si ofreces servicio de guardería, debes seleccionar al menos un día disponible (lunes a viernes).")
            tarifas_guarderia = [cleaned_data.get('guarderia_dia_completo'), cleaned_data.get('guarderia_medio_dia')]
            if not any(tarifas_guarderia):
                raise forms.ValidationError("Si ofreces servicio de guardería, debes especificar al menos una tarifa (día completo o medio día).")
        
        # Validación personalizada para tipos_mascotas
        # Como el template usa checkboxes personalizados, necesitamos verificar manualmente
        if not cleaned_data.get('tipos_mascotas'):
            # Si no llegó ningún valor, podemos intentar obtenerlo directamente del request
            # Por ahora, lo haremos opcional pero con una sugerencia
            pass  # No es obligatorio, pero se podría validar si es necesario
        
        # Validación de información específica de vivienda según tipo
        tipo_vivienda = cleaned_data.get('tipo_vivienda')
        
        if tipo_vivienda == 'casa':
            # Validaciones específicas para casas
            altura_cerco = cleaned_data.get('altura_cerco')
            if altura_cerco and (altura_cerco < 100 or altura_cerco > 300):
                self.add_error('altura_cerco', 'La altura del cerco debe estar entre 100 y 300 cm.')
        
        elif tipo_vivienda == 'departamento':
            # Validaciones específicas para departamentos
            piso = cleaned_data.get('piso_departamento')
            if piso and (piso < 1 or piso > 50):
                self.add_error('piso_departamento', 'El piso debe estar entre 1 y 50.')
        
        return cleaned_data


class CustomUserEditForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email']
        # Agrega aquí todos los campos de CustomUser que desees editar
        
        
        
class EditProfileForm(forms.ModelForm):
    
    class Meta:
        model = UserProfile
        fields = ['calle_numero', 'info_adicional', 'comuna', 'region', 'postal_code', 'country', 'profile_picture', 'phone_number', 'rut', 'fecha_nacimiento', 'genero', 'newsletter_email', 'newsletter_telefono', 'latitude', 'longitude']
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'}),
            'last_name': forms.HiddenInput(),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
            # Otros widgets según sea necesario
        }
        
    
        
        
        
    def __init__(self, *args, **kwargs):
        super(EditProfileForm, self).__init__(*args, **kwargs)

        # Establecer valores iniciales para campos que son None
        if self.instance:
            if self.instance.country is None or self.instance.country.strip() == '':
                self.initial['country'] = 'Chile'





class ABCPetHostForm1(forms.ModelForm):
    TIPOS_CUENTA = [
        ('Hotel', 'Hotel'),
        ('En casa de la mascota', 'En casa de la mascota'),
        ('Paseo mascota', 'Paseo mascota'),
        ('Guarderia', 'Guarderia'),
        # Añadir más tipos de cuenta según sea necesario
    ]

    tipo_cuenta = forms.ChoiceField(choices=TIPOS_CUENTA, label='Tipo de Cuenta', required=False)

    class Meta:
        model = ABCPetHost
        fields = '__all__'
        


class ABCPetHostForm2(forms.ModelForm):
    TIPOS_CUENTA = [
        ('Hotel', 'Hotel'),
        ('En casa de la mascota', 'En casa de la mascota'),
        ('Paseo mascota', 'Paseo mascota'),
        ('Guarderia', 'Guarderia'),
        # Añadir más tipos de cuenta según sea necesario
    ]

    tipo_cuenta = forms.ChoiceField(choices=TIPOS_CUENTA, label='Tipo de Cuenta', required=False)

    class Meta:
        model = ABCPetHost
        fields = '__all__'
        
        

class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label="Contraseña antigua",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )
    new_password1 = forms.CharField(
        label="Nueva contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )
    new_password2 = forms.CharField(
        label="Confirma nueva contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )
    
    
    
class UserForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff']  # Ajusta los campos según tus necesidades


class CedulaChilenaForm(forms.ModelForm):
    """
    Formulario para subir y validar cédulas chilenas
    """
    
    class Meta:
        model = CedulaChilena
        fields = [
            'imagen_documento',
        ]
        widgets = {
            'imagen_documento': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'required': True
            }),
        }
        labels = {
            'imagen_documento': 'Subir Cédula de Identidad',
        }
        help_texts = {
            'imagen_documento': 'Sube una imagen clara de tu cédula de identidad chilena (formato antiguo o nuevo). Formatos permitidos: JPG, PNG. Tamaño máximo: 5MB.',
        }
    
    def clean_imagen_documento(self):
        """
        Validación personalizada para la imagen
        """
        imagen = self.cleaned_data.get('imagen_documento')
        
        if imagen:
            # Validar tamaño (5MB máximo)
            if imagen.size > 5 * 1024 * 1024:
                raise ValidationError('El archivo es muy grande. Tamaño máximo permitido: 5MB.')
            
            # Validar tipo de archivo
            allowed_types = ['image/jpeg', 'image/jpg', 'image/png']
            if imagen.content_type not in allowed_types:
                raise ValidationError('Formato no válido. Solo se permiten archivos JPG y PNG.')
            
            # Validar dimensiones mínimas
            try:
                from PIL import Image
                img = Image.open(imagen)
                width, height = img.size
                
                if width < 400 or height < 300:
                    raise ValidationError('La imagen debe tener al menos 400x300 píxeles para una lectura óptima.')
                    
            except Exception as e:
                raise ValidationError('Error al procesar la imagen. Asegúrate de que sea un archivo válido.')
        
        return imagen


class CedulaChilenaAdminForm(forms.ModelForm):
    """
    Formulario para el admin de Django con todos los campos
    """
    
    class Meta:
        model = CedulaChilena
        fields = '__all__'
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'}),
            'fecha_emision': forms.DateInput(attrs={'type': 'date'}),
            'fecha_vencimiento': forms.DateInput(attrs={'type': 'date'}),
            'texto_ocr_extraido': forms.Textarea(attrs={'rows': 10}),
            'motivo_rechazo': forms.Textarea(attrs={'rows': 5}),
        }