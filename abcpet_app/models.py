from django.db import models
from django.contrib.auth.models import AbstractUser 
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django import forms
from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from django.contrib.auth.models import User
import uuid
from multiselectfield import MultiSelectField
from .constants import DIAS_SEMANA
from django.apps import AppConfig

from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from .host_image import HostImage
from multiselectfield import MultiSelectField
from django.utils import timezone
from datetime import timedelta


















class UserProfile(models.Model):
    REGIONES_CHILE = [
        ('Región Metropolitana', 'Región Metropolitana'),
        ('Otra', 'Otra'),
    ]
    
    COMUNAS_SANTIAGO = [
        ('Alhué', 'Alhué'),
    ('Buin', 'Buin'),
    ('Calera de Tango', 'Calera de Tango'),
    ('Cerrillos', 'Cerrillos'),
    ('Cerro Navia', 'Cerro Navia'),
    ('Colina', 'Colina'),
    ('Conchalí', 'Conchalí'),
    ('Curacaví', 'Curacaví'),
    ('El Bosque', 'El Bosque'),
    ('El Monte', 'El Monte'),
    ('Estación Central', 'Estación Central'),
    ('Huechuraba', 'Huechuraba'),
    ('Independencia', 'Independencia'),
    ('Isla de Maipo', 'Isla de Maipo'),
    ('La Cisterna', 'La Cisterna'),
    ('La Florida', 'La Florida'),
    ('La Granja', 'La Granja'),
    ('La Pintana', 'La Pintana'),
    ('La Reina', 'La Reina'),
    ('Lampa', 'Lampa'),
    ('Las Condes', 'Las Condes'),
    ('Lo Barnechea', 'Lo Barnechea'),
    ('Lo Espejo', 'Lo Espejo'),
    ('Lo Prado', 'Lo Prado'),
    ('Macul', 'Macul'),
    ('Maipú', 'Maipú'),
    ('María Pinto', 'María Pinto'),
    ('Melipilla', 'Melipilla'),
    ('Ñuñoa', 'Ñuñoa'),
    ('Padre Hurtado', 'Padre Hurtado'),
    ('Paine', 'Paine'),
    ('Pedro Aguirre Cerda', 'Pedro Aguirre Cerda'),
    ('Peñaflor', 'Peñaflor'),
    ('Peñalolén', 'Peñalolén'),
    ('Pirque', 'Pirque'),
    ('Providencia', 'Providencia'),
    ('Pudahuel', 'Pudahuel'),
    ('Puente Alto', 'Puente Alto'),
    ('Quilicura', 'Quilicura'),
    ('Quinta Normal', 'Quinta Normal'),
    ('Recoleta', 'Recoleta'),
    ('Renca', 'Renca'),
    ('San Bernardo', 'San Bernardo'),
    ('San Joaquín', 'San Joaquín'),
    ('San José de Maipo', 'San José de Maipo'),
    ('San Miguel', 'San Miguel'),
    ('San Pedro', 'San Pedro'),
    ('San Ramón', 'San Ramón'),
    ('Santiago', 'Santiago'),
    ('Talagante', 'Talagante'),
    ('Tiltil', 'Tiltil'),
    ('Vitacura', 'Vitacura')
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    calle_numero = models.CharField(max_length=255, blank=True, null=True, verbose_name="Calle y Número")
    info_adicional = models.CharField(max_length=255, blank=True, null=True, verbose_name="Información Adicional")
    comuna = models.CharField(max_length=255, choices=COMUNAS_SANTIAGO, default='Valor por Defecto', verbose_name="Comuna")
    region = models.CharField(max_length=100, choices=REGIONES_CHILE, default='Valor por Defecto', verbose_name="Región")
    postal_code = models.CharField(max_length=10, blank=True, null=True)
    country = models.CharField(max_length=255, blank=True, null=True)
    
    # Coordenadas geográficas para Google Maps
    latitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True, verbose_name="Latitud")
    longitude = models.DecimalField(max_digits=10, decimal_places=7, blank=True, null=True, verbose_name="Longitud")
    
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    data_sharing_enabled = models.BooleanField(default=False)
    service_related_settings = models.CharField(max_length=255, blank=True, null=True)
    rut = models.CharField(max_length=12, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    genero = models.CharField(max_length=20, choices=[('Masculino', 'Masculino'), ('Femenino', 'Femenino'), ('Otro', 'Otro'), ('Prefiero no decirlo', 'Prefiero no decirlo')], blank=True)
    newsletter_email = models.BooleanField(default=False)
    newsletter_telefono = models.BooleanField(default=False)
    desea_verificacion = models.BooleanField(default=False, blank=True)


    
    

    
    def __str__(self):
        return self.user.username
    


#modelo de datos para generar codigo de 8 digitos, confirmación de cuenta ABCPET..
class OTPCode(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    code = models.CharField(max_length=8)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    

class UserPayment(models.Model):
    user = models.ForeignKey('abcpet_app.CustomUser', on_delete=models.CASCADE)
    card_number = models.CharField(max_length=16)
    cvc = models.CharField(max_length=3)
    expiration_date = models.CharField(max_length=5, help_text='Formato DD/AA')
    card_type = models.CharField(max_length=10, blank=True, null=True)

    def __str__(self):
        return f'{self.user.username} - {self.card_number}'







class UserWallet(models.Model):
    user = models.ForeignKey('abcpet_app.CustomUser', on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    promo_used = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username}'s Wallet"

class Transaccion(models.Model):
    wallet = models.ForeignKey(UserWallet, related_name='transacciones', on_delete=models.CASCADE)
    descripcion = models.CharField(max_length=255)
    monto = models.DecimalField(max_digits=10, decimal_places=2)

@receiver(post_save, sender=User)
def create_user_wallet(sender, instance, created, **kwargs):
    if created:
        UserWallet.objects.get_or_create(user=instance, defaults={'balance': 0})

@receiver(post_save, sender=User)
def save_user_wallet(sender, instance, **kwargs):
    # Solo intentar guardar si el wallet existe
    if hasattr(instance, 'userwallet'):
        try:
            instance.userwallet.save()
        except UserWallet.DoesNotExist:
            # Crear el wallet si no existe
            UserWallet.objects.create(user=instance, balance=0)








class LoginDetail(models.Model):
    user = models.ForeignKey('abcpet_app.CustomUser', on_delete=models.CASCADE)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.ip_address} - {self.timestamp}"

    @classmethod
    def get_login_details(cls, user):
        return cls.objects.filter(user=user).order_by('-timestamp')

    class Meta:
        verbose_name = "Detalle de Login"
        verbose_name_plural = "Detalles de Login"
        ordering = ['-timestamp']
    
    
    



class Mascota(models.Model):
    user = models.ForeignKey('abcpet_app.CustomUser', on_delete=models.CASCADE)

    # Detalles de la mascota
    TIPO_CHOICES = [("Perro", _("Perro")), ("Gato", _("Gato"))]
    tipo_mascota = models.CharField(max_length=10, choices=TIPO_CHOICES)
    raza = models.CharField(max_length=255)
    nombre_mascota = models.CharField(max_length=255)
    peso = models.DecimalField(max_digits=5, decimal_places=2)
    edad = models.IntegerField()
    SEXO_CHOICES = [("Macho", _("Macho")), ("Hembra", _("Hembra"))]
    sexo = models.CharField(max_length=10, choices=SEXO_CHOICES)
    

    # Detalles adicionales
    con_microchip = models.BooleanField(default=False)
    esterilizado_castrado = models.BooleanField(default=False)
    amigable_con_ninos = models.BooleanField(default=False)
    amigable_con_perros = models.BooleanField(default=False)
    fecha_adopcion_nacimiento = models.DateField()
    sobre_tu_mascota = models.TextField()

    # Información de cuidado
    ENERGIA_CHOICES = [("Alto", _("Alto")), ("Medio", _("Medio")), ("Bajo", _("Bajo"))]
    nivel_energia = models.CharField(max_length=10, choices=ENERGIA_CHOICES)
    HORARIO_ALIMENTACION_CHOICES = [("Manana", _("Mañana")), ("Tarde", _("Tarde")), ("Noche", _("Noche"))]
    horario_alimentacion = MultiSelectField(choices=HORARIO_ALIMENTACION_CHOICES, max_length=50)
    DEJAR_SOLO_CHOICES = [("1_2_horas", _("1 a 2 horas")), ("2_4_horas", _("2 a 4 horas")), ("4_12_horas", _("4 a 12 horas")), ("12_24_horas", _("12 a 24 horas"))]
    puede_dejar_solo = models.CharField(max_length=20, choices=DEJAR_SOLO_CHOICES)
    
    
    consume_medicacion = models.BooleanField(default=False)
    
    
    
    medicamentos = models.CharField(max_length=255, blank=True, null=False)
    detalles_medicacion = models.TextField(blank=True, null=True)
    algo_mas_ninera_deba_saber = models.TextField()



    # Información de salud
    informacion_veterinaria = models.TextField()
    proveedor_seguro_mascotas = models.CharField(max_length=255, blank=True)
    
    
    def save(self, *args, **kwargs):
        if not self.consume_medicacion:
            self.detalles_medicacion = ""  # Limpia el campo si no consume medicación
        super().save(*args, **kwargs)
    
    
    @staticmethod
    def get_razas_por_tipo(tipo_mascota):
        razas_perro = ['Seleciona la raza de tu Perro', 'Mestizo','Afghan Hound','Airedale Terrier', 'Akita Americano', 'Akita Inu', 'Alaskan Malamute', 'American Staffordshire Terrier', 'Australian Cattle Dog', 'Australian Shepherd', 'Basenji', 'Basset Hound', 'Beagle', 'Beagle Harrier', 'Bedlington Terrier', 'Bernese Mountain Dog', 'Bichón Frisé', 'Bichón Habanero', 'Bichón Maltés', 'Bobtail', 'Bóxer', 'Boyero', 'Boyero de Australia', 'Boyero de Berna', 'Boyero de Flandes', 'Braco Alemán de pelo corto', 'Braco Alemán de pelo duro', 'Braco de Weimar', 'Briard', 'Brittany Spaniel', 'Bull Terrier', 'Bulldog', 'Bulldog Americano', 'Bulldog Campeiro', 'Bulldog Francés', 'Bulldog Inglés', 'Cairn Terrier', 'Cane Corso', 'Caniche Enano', 'Caniche Gigante', 'Caniche Toy', 'Cavalier King Charles Spaniel', 'Chesapeake Bay Retriever', 'Chihuahua', 'Chihuahua de pelo corto', 'Chihuahua de pelo largo', 'Chin Japonés', 'Chow Chow', 'Cirneco del Etna', 'Clumber Spaniel', 'Cobrador Dorado', 'Cobrador Negro', 'Cocker Spaniel', 'Collie', 'Coonhound', 'Corgi Galés de Cardigan', 'Corgi Galés de Pembroke', 'Cotón de Tulear', 'Curly-Coated Retriever', 'Dachshund', 'Dachshund de pelo corto', 'Dachshund de pelo largo', 'Dálmata', 'Dandie Dinmont Terrier', 'Doberman Pinscher', 'Dogo', 'Dogo Argentino', 'Dogo Canario', 'Dogo de Burdeos', 'Elkhound Noruego', 'Eskimo Americano', 'Eskimo Miniatura', 'Field Spaniel', 'Fila Brasileiro', 'Flat-Coated Retriever', 'Fox Terrier', 'Fox Terrier de Pelo Duro', 'Fox Terrier de Pelo Liso', 'Galgo', 'Galgo Español', 'Galgo Italiano', 'Golden Retriever', 'Gran Danés', 'Gran Pirineo', 'Gran Sabueso Anglofrancés Tricolor', 'Gran Sabueso Azul de Gascuña', 'Gran Sabueso Suizo', 'Greyhound', 'Grifón de Bruselas', 'Grifón de Pelo Duro', 'Harrier', 'Havanese', 'Husky Siberiano', 'Irish Red and White Setter', 'Irish Setter', 'Irish Terrier', 'Irish Wolfhound', 'Jack Russell Terrier', 'Japanese Chin', 'Japanese Spitz', 'Kai Ken', 'Keeshond', 'Kerry Blue Terrier', 'King Charles Spaniel', 'Klee Kai', 'Komondor', 'Kuvasz', 'Labrador Retriever', 'Lagotto Romagnolo', 'Lakeland Terrier', 'Leonberger', 'Lhasa Apso', 'Löwchen', 'Malinois', 'Maltese', 'Manchester Terrier', 'Mastiff', 'Mastín Napolitano', 'Miniature Schnauzer', 'Mudi', 'Norfolk Terrier', 'Norwegian Buhund', 'Norwich Terrier', 'Nova Scotia Duck Tolling Retriever', 'Otterhound', 'Ovejero Croata', 'Ovejero de Shiloh', 'Papillon', 'Parson Russell Terrier', 'Pastor Alemán', 'Pastor Australiano', 'Pastor Belga Laekenois', 'Pastor Belga Malinois', 'Pastor Belga Tervueren', 'Pastor de Anatolia', 'Pastor de Brie', 'Pastor de Shetland', 'Pastor Polaco de Tierras Bajas', 'Pekingese', 'Pembroke Welsh Corgi', 'Perdiguero de Burgos', 'Perdiguero Portugués', 'Perro Crestado Chino', 'Perro de Agua Español', 'Perro de Canaan', 'Perro de Montaña Bernés', 'Perro de Pastor Mallorquín', 'Perro de Presa Canario', 'Perro de Presa Mallorquín', 'Perro Esquimal Americano', 'Perro Esquimal Canadiense', 'Perro Lobo Checoslovaco', 'Perro sin Pelo del Perú', 'Petit Basset Griffon Vendeen', 'Pharaoh Hound', 'Pinscher Miniatura', 'Pit Bull Terrier', 'Podenco Canario', 'Podenco Ibicenco', 'Podenco Portugués', 'Pointer Alemán', 'Pomerania', 'Poodle', 'Poodle Miniatura', 'Poodle Toy', 'Pug', 'Retriever de Nueva Escocia', 'Rottweiler', 'Samoyedo', 'Schnauzer Gigante', 'Schnauzer Miniatura', 'Scottish Terrier', 'Setter Gordon', 'Setter Irlandés', 'Shar Pei', 'Shetland Sheepdog', 'Shiba Inu', 'Shih Tzu', 'Siberian Husky', 'Staffordshire Bull Terrier', 'Terranova', 'Terrier Chileno', 'Terrier Ruso Negro', 'West Highland White Terrier', 'Whippet', 'Yorkshire Terrier']
        razas_gato = ['Seleciona la raza de tu Gato', 'Doméstico Común', 'Persa', 'Siamés', 'Maine Coon', 'Bengalí', 'Sphynx', 'Ragdoll', 'Manx', 'British Shorthair', 'Scottish Fold', 'Otro raza Gato']
        if tipo_mascota == 'Perro':
            return razas_perro
        elif tipo_mascota == 'Gato':
            return razas_gato
        else:
            return []
        
        

 

    
    
    
class MascotaFoto(models.Model):
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE)
    imagen = models.ImageField(upload_to='mascota_photos/', default='mascota_photos/default.jpg')
    fecha_subida = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'Foto de {self.mascota.nombre_mascota}'
    
    
    
    
    
    
    



class MultipleChoiceField(models.TextField):
    """Campo personalizado para manejar múltiples opciones como texto separado por comas"""
    
    def from_db_value(self, value, expression, connection):
        if value is None:
            return []
        return value.split(',')

    def to_python(self, value):
        if isinstance(value, list):
            return value
        if value is None:
            return []
        return value.split(',')

    def get_prep_value(self, value):
        if value is None:
            return ''
        return ','.join(value)

    def formfield(self, **kwargs):
        return super().formfield(**kwargs)
    
    


class ABCPetHost(models.Model):
    # Relación con el modelo de usuario
    user = models.OneToOneField('abcpet_app.CustomUser', on_delete=models.CASCADE, unique=True, blank=True)

    

    # Servicios y sus tarifas - Sistema mejorado
    servicio_hotel = models.BooleanField(default=False, verbose_name="Hotel en casa (recibir mascotas en mi casa)", blank=True)
    servicio_en_casa_mascota = models.BooleanField(default=False, verbose_name="Cuidado en casa de la mascota", blank=True)
    servicio_paseo_mascota = models.BooleanField(default=False, verbose_name="Paseo de mascotas", blank=True)
    servicio_guarderia = models.BooleanField(default=False, verbose_name="Guardería diaria", blank=True)

    # === HOTEL EN CASA (RECIBIR MASCOTAS) ===
    # Días disponibles para hotel (checkbox múltiple)
    hotel_lunes = models.BooleanField(default=False, blank=True)
    hotel_martes = models.BooleanField(default=False, blank=True)
    hotel_miercoles = models.BooleanField(default=False, blank=True)
    hotel_jueves = models.BooleanField(default=False, blank=True)
    hotel_viernes = models.BooleanField(default=False, blank=True)
    hotel_sabado = models.BooleanField(default=False, blank=True)
    hotel_domingo = models.BooleanField(default=False, blank=True)
    
    # Tarifas individuales por día para hotel
    hotel_precio_lunes = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                           verbose_name="Precio lunes", help_text="Tarifa por noche (24 horas) - Rango sugerido: $25,000 - $35,000")
    hotel_precio_martes = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                            verbose_name="Precio martes", help_text="Tarifa por noche (24 horas) - Rango sugerido: $25,000 - $35,000")
    hotel_precio_miercoles = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                               verbose_name="Precio miércoles", help_text="Tarifa por noche (24 horas) - Rango sugerido: $25,000 - $35,000")
    hotel_precio_jueves = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                            verbose_name="Precio jueves", help_text="Tarifa por noche (24 horas) - Rango sugerido: $25,000 - $35,000")
    hotel_precio_viernes = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                             verbose_name="Precio viernes", help_text="Tarifa por noche (24 horas) - Rango sugerido: $25,000 - $35,000")
    hotel_precio_sabado = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                            verbose_name="Precio sábado", help_text="Tarifa por noche (24 horas) - Rango sugerido: $25,000 - $35,000")
    hotel_precio_domingo = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                             verbose_name="Precio domingo", help_text="Tarifa por noche (24 horas) - Rango sugerido: $25,000 - $35,000")
    
    # Tarifa por noche (check-in con 12 horas de diferencia) - DEPRECADO, usar precios individuales
    hotel_tarifa_noche = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(10000), MaxValueValidator(50000)], 
                                           verbose_name="Tarifa por noche", help_text="Check-in hasta 24 horas de estadía - Rango sugerido: $25,000 - $35,000")

    # === PASEO DE MASCOTAS ===
    # Días disponibles para paseos
    paseo_lunes = models.BooleanField(default=False, blank=True)
    paseo_martes = models.BooleanField(default=False, blank=True)
    paseo_miercoles = models.BooleanField(default=False, blank=True)
    paseo_jueves = models.BooleanField(default=False, blank=True)
    paseo_viernes = models.BooleanField(default=False, blank=True)
    paseo_sabado = models.BooleanField(default=False, blank=True)
    paseo_domingo = models.BooleanField(default=False, blank=True)
    # Tarifas por horario para paseos (por hora)
    paseo_tarifa_manana = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(4000), MaxValueValidator(8000)], 
                                            verbose_name="Tarifa mañana", help_text="Precio por hora de paseo - Rango: $4,000 - $8,000")
    paseo_tarifa_tarde = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(4000), MaxValueValidator(8000)], 
                                           verbose_name="Tarifa tarde", help_text="Precio por hora de paseo - Rango: $4,000 - $8,000")
    paseo_tarifa_noche = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(4000), MaxValueValidator(8000)], 
                                           verbose_name="Tarifa noche", help_text="Precio por hora de paseo - Rango: $4,000 - $8,000")

    # === CUIDADO EN CASA DE LA MASCOTA (PETSITTING A DOMICILIO) ===
    # Días disponibles para cuidado en casa
    casa_lunes = models.BooleanField(default=False, blank=True)
    casa_martes = models.BooleanField(default=False, blank=True)
    casa_miercoles = models.BooleanField(default=False, blank=True)
    casa_jueves = models.BooleanField(default=False, blank=True)
    casa_viernes = models.BooleanField(default=False, blank=True)
    casa_sabado = models.BooleanField(default=False, blank=True)
    casa_domingo = models.BooleanField(default=False, blank=True)
    # Tarifas por tipo de servicio a domicilio
    casa_tarifa_visita_corta = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(6000), MaxValueValidator(10000)], 
                                                 verbose_name="Visita corta (30-60 min)", help_text="Chequeo, alimentación, agua, limpieza - Rango: $6,000 - $10,000")
    casa_tarifa_bloque_tiempo = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(12000), MaxValueValidator(18000)], 
                                                  verbose_name="Bloque mañana/tarde (2-3 horas)", help_text="Cuidado extendido con juegos - Rango: $12,000 - $18,000")
    casa_tarifa_noche_completa = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(25000), MaxValueValidator(40000)], 
                                                   verbose_name="Noche completa/overnight (8-12 horas)", help_text="Cuidado nocturno completo - Rango: $25,000 - $40,000")

    # === GUARDERÍA DIARIA (RECIBIR MASCOTAS EN MI CASA) ===
    # Días disponibles para guardería (solo lunes a viernes)
    guarderia_lunes = models.BooleanField(default=False, blank=True)
    guarderia_martes = models.BooleanField(default=False, blank=True)
    guarderia_miercoles = models.BooleanField(default=False, blank=True)
    guarderia_jueves = models.BooleanField(default=False, blank=True)
    guarderia_viernes = models.BooleanField(default=False, blank=True)
    # Tarifas por tipo de jornada
    guarderia_dia_completo = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(18000), MaxValueValidator(35000)], 
                                               verbose_name="Día completo (8-10 horas)", help_text="Jornada completa de cuidado - Rango: $18,000 - $35,000")
    guarderia_medio_dia = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(12000), MaxValueValidator(20000)], 
                                            verbose_name="Medio día (4-5 horas)", help_text="Media jornada de cuidado - Rango: $12,000 - $20,000")

    # === CONFIGURACIONES ESPECÍFICAS PARA HOTEL EN CASA ===
    # Capacidad y compatibilidad
    maximo_mascotas_simultaneas = models.PositiveIntegerField(blank=True, null=True, validators=[MinValueValidator(1), MaxValueValidator(10)], 
                                                            verbose_name="Cantidad máxima de mascotas que acepta a la vez", 
                                                            help_text="Número máximo de mascotas que puedes cuidar al mismo tiempo")
    tiene_mascotas_propias = models.BooleanField(default=False, blank=True, verbose_name="¿Tienes mascotas propias?", 
                                               help_text="Indica si tienes mascotas en tu hogar para evaluar compatibilidad")
    
    # Servicios adicionales para hotel
    paseos_incluidos = models.BooleanField(default=False, blank=True, verbose_name="Paseos diarios incluidos")
    cantidad_paseos_incluidos = models.PositiveIntegerField(blank=True, null=True, validators=[MinValueValidator(1), MaxValueValidator(5)], 
                                                          verbose_name="Cantidad de paseos incluidos por día", 
                                                          help_text="Si los paseos están incluidos, ¿cuántos por día?")
    valor_paseo_adicional = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(3000), MaxValueValidator(8000)], 
                                              verbose_name="Valor por paseo adicional", 
                                              help_text="Si no están incluidos, precio por paseo extra")
    
    bano_cepillado_incluido = models.BooleanField(default=False, blank=True, verbose_name="Baño y cepillado incluido")
    valor_bano_cepillado = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(5000), MaxValueValidator(15000)], 
                                             verbose_name="Valor por baño + cepillado", 
                                             help_text="Precio por servicio de baño y cepillado")
    
    veterinaria_referencia = models.CharField(max_length=200, blank=True, verbose_name="Veterinaria de referencia más cercana", 
                                            help_text="Nombre y ubicación de la veterinaria más cercana")
    experiencia_emergencias = models.BooleanField(default=False, blank=True, verbose_name="Experiencia en manejo de emergencias", 
                                                 help_text="¿Tienes experiencia manejando emergencias médicas con mascotas?")

    # Datos de localización y preferencias - Solo comunas habilitadas inicialmente
    COMUNAS_SANTIAGO = (
        # Comunas actualmente disponibles - Sector Oriente Santiago
        ('lo_barnechea', 'Lo Barnechea'),
        ('vitacura', 'Vitacura'),
        ('las_condes', 'Las Condes'),
        ('la_reina', 'La Reina'),
        ('penalolen', 'Peñalolén'),
        ('nunoa', 'Ñuñoa (semi-oriente)'),
        ('providencia', 'Providencia'),
        
        # Nota: Más comunas se habilitarán progresivamente
        # Debes residir dentro de una de estas comunas para habilitar tu cuenta
    )

    comuna_host = models.CharField(max_length=255, choices=COMUNAS_SANTIAGO, default='las_condes', verbose_name="Comuna para Host", blank=True)
    direccion = models.CharField(max_length=200, blank=True, verbose_name="Dirección", help_text="Ingresa tu dirección completa")
    region = models.CharField(max_length=100, default='Metropolitana', choices=(('Metropolitana', 'Metropolitana'),), blank=True)

    # Disponibilidad y preferencias generales
    en_casa_tiempo_completo = models.BooleanField(default=False, blank=True)
    tipos_mascotas = models.CharField(max_length=300, blank=True, help_text="Tipos de mascotas separados por comas")
    aviso_previo = models.CharField(max_length=100, blank=True)
    maximo_clientes_por_dia = models.PositiveIntegerField(blank=True, null=True, verbose_name="Máximo de clientes por día") 

    tipo_vivienda = models.CharField(max_length=100, blank=True)
    tipo_jardin = models.CharField(max_length=100, blank=True)
    expectativas_casa = models.TextField(blank=True, verbose_name="Expectativas de la casa", help_text="Describe cómo es tu propiedad para recibir animales")

    # === INFORMACIÓN ESPECÍFICA POR TIPO DE VIVIENDA ===
    # Para Casa
    patio_cercado = models.BooleanField(default=False, blank=True, verbose_name="¿Patio cercado?")
    tamano_patio = models.CharField(max_length=50, blank=True, choices=[
        ('pequeno', 'Pequeño (menos de 20m²)'),
        ('mediano', 'Mediano (20-50m²)'),
        ('grande', 'Grande (más de 50m²)')
    ], verbose_name="Tamaño del patio")
    altura_cerco = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(100), MaxValueValidator(300)], 
                                     verbose_name="Altura del cerco (cm)")
    
    # Para Departamento
    piso_departamento = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(1), MaxValueValidator(50)], 
                                          verbose_name="Piso del departamento")
    balcon_disponible = models.BooleanField(default=False, blank=True, verbose_name="¿Tiene balcón?")
    balcon_con_malla = models.BooleanField(default=False, blank=True, verbose_name="¿Balcón con malla de seguridad?")
    ascensor_disponible = models.BooleanField(default=False, blank=True, verbose_name="¿Edificio con ascensor?")
    
    # Para Parcela/Sitio
    terreno_tamano = models.CharField(max_length=50, blank=True, choices=[
        ('pequeno', 'Pequeño (menos de 500m²)'),
        ('mediano', 'Mediano (500-1000m²)'),
        ('grande', 'Grande (más de 1000m²)')
    ], verbose_name="Tamaño del terreno")
    areas_verdes = models.BooleanField(default=False, blank=True, verbose_name="¿Amplias áreas verdes?")
    acceso_vehicular = models.BooleanField(default=False, blank=True, verbose_name="¿Acceso vehicular directo?")

    # Álbum del host - múltiples fotos de la propiedad
    album_foto_1 = models.ImageField(upload_to='album_host_images', blank=True, null=True, verbose_name="Foto 1 de la propiedad")
    album_foto_2 = models.ImageField(upload_to='album_host_images', blank=True, null=True, verbose_name="Foto 2 de la propiedad")
    album_foto_3 = models.ImageField(upload_to='album_host_images', blank=True, null=True, verbose_name="Foto 3 de la propiedad")
    album_foto_4 = models.ImageField(upload_to='album_host_images', blank=True, null=True, verbose_name="Foto 4 de la propiedad")

    # Preferencias adicionales
    mascotas_varias_familias = models.BooleanField(default=False, blank=True)
    cachorros_menos_1_ano = models.BooleanField(default=False, blank=True)
    perros_sin_entrenar = models.BooleanField(default=False, blank=True)
    machos_no_castrados = models.BooleanField(default=False, blank=True)
    hembras_no_esterilizadas = models.BooleanField(default=False, blank=True)
    hembras_en_celo = models.BooleanField(default=False, blank=True)
    perros_juguetones = models.BooleanField(default=False, blank=True)
    gatos_sin_esterilizar_castrar = models.BooleanField(default=False, blank=True)

    # Políticas y referencias
    politica_cancelacion = models.CharField(max_length=100, blank=True)
    email_referencia1 = models.EmailField(blank=True)
    email_referencia2 = models.EmailField(blank=True)

    # Experiencia y descripción personal
    anos_experiencia = models.IntegerField(blank=True, null=True, verbose_name="Años de experiencia", help_text="Años de experiencia cuidando mascotas")
    titular_atractivo = models.CharField(max_length=200, blank=True, verbose_name="Titular atractivo", help_text="Frase que describa tu perfil de cuidador")
    experiencia_cuidado_mascotas = models.TextField(blank=True, verbose_name="Experiencia cuidando mascotas", help_text="Describe tu experiencia previa cuidando mascotas")
    rutina_diaria = models.TextField(blank=True, verbose_name="Rutina diaria", help_text="Describe tu rutina diaria típica")
    
    # Conocimientos especializados y certificaciones
    conocimientos_adiestramiento = models.BooleanField(default=False, blank=True, verbose_name="¿Tienes conocimientos en adiestramiento?", 
                                                      help_text="Marca si tienes experiencia en adiestramiento de mascotas")
    certificaciones_veterinarias = models.BooleanField(default=False, blank=True, verbose_name="¿Tienes certificaciones veterinarias?", 
                                                       help_text="Marca si tienes certificaciones médico-veterinarias")
    otras_certificaciones = models.BooleanField(default=False, blank=True, verbose_name="¿Tienes otras certificaciones?", 
                                               help_text="Marca si tienes otras certificaciones relacionadas con el cuidado animal")
    
    # Documentos de certificaciones (aumentan visibilidad del perfil)
    certificado_adiestramiento = models.FileField(upload_to='certificaciones/', blank=True, null=True, 
                                                 verbose_name="Certificado de adiestramiento", 
                                                 help_text="Sube tu certificado de adiestramiento para aumentar la visibilidad de tu perfil")
    certificado_veterinario = models.FileField(upload_to='certificaciones/', blank=True, null=True, 
                                             verbose_name="Certificado médico veterinario", 
                                             help_text="Sube tu certificado veterinario para aumentar la visibilidad de tu perfil")
    otros_certificados = models.FileField(upload_to='certificaciones/', blank=True, null=True, 
                                        verbose_name="Otros certificados", 
                                        help_text="Sube otros certificados relacionados con el cuidado animal")

    # Fotos y verificación
    foto_perfil = models.ImageField(upload_to='fotos_perfil', blank=True, null=True)
    foto_identificacion = models.ImageField(upload_to='fotos_id', blank=True, null=True)
    comprobante_domicilio = models.ImageField(upload_to='fotos_domicilio', blank=True, null=True)
    fotos_casa = models.ImageField(upload_to='fotos_casa', blank=True, null=True)

    # Verificación de cuenta y aprobación
    desea_verificacion = models.BooleanField(default=False, verbose_name="Desea verificación", help_text="Verificación en terreno por veterinario ($50.000) - Destacará su perfil")
    aprobado = models.BooleanField(default=False, blank=True)

    # Campo existente del álbum (lo mantenemos por compatibilidad)
    album_host_images = models.ImageField(upload_to='album_host_images', blank=True, null=True)

    
    


    ESTADO_VERIFICACION = (
        ('si', 'Verificado'),
        ('no', 'No Verificado'),
        ('pendiente', 'Pendiente de Verificación'),
    )

    estado_verificacion = models.CharField(max_length=20, choices=ESTADO_VERIFICACION, default='pendiente', verbose_name="Estado de Verificación", blank=True)
    
    # Campo para disponibilidad en búsquedas públicas
    disponible_para_reservas = models.BooleanField(default=False, verbose_name="Disponible para reservas", 
                                                   help_text="Solo hosts verificados con servicios activos pueden estar disponibles para reservas")

    def __str__(self):
        return self.user.username if self.user else 'Anfitrión sin Usuario'

    def is_config_complete(self):
        # Verifica si los campos obligatorios están llenos
        campos_obligatorios = [
            self.aprobado,  # Asumiendo que es obligatorio
        ]

        return all(campos_obligatorios)

    

class DiaDisponible(models.Model):
    DIAS_SEMANA = (
        ('lunes', 'Lunes'),
        ('martes', 'Martes'),
        ('miercoles', 'Miércoles'),
        ('jueves', 'Jueves'),
        ('viernes', 'Viernes'),
        ('sabado', 'Sábado'),
        ('domingo', 'Domingo'),
    )
    
    dia = models.CharField(max_length=100, choices=DIAS_SEMANA, verbose_name="Día disponible para paseo", blank=True)
    
    def __str__(self):
        return self.dia

 
    
    



class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    is_confirmed = models.BooleanField(default=False)  # Nuevo campo para confirmación de email

    def __str__(self):
        return self.username
    
    


class EmailConfirmationToken(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    token = models.CharField(max_length=64, default=uuid.uuid4)
    created_at = models.DateTimeField(auto_now_add=True)
    
    
    

    

    
    

class PasswordResetCode(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        now = timezone.now()
        expiration_time = self.created_at + timedelta(minutes=15)
        return now <= expiration_time and not self.is_used


class CedulaChilena(models.Model):
    """
    Modelo para almacenar información extraída de cédulas chilenas
    """
    FORMATO_CHOICES = [
        ('antiguo', 'Formato Antiguo'),
        ('nuevo', 'Formato Nuevo'),
    ]
    
    SEXO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Femenino'),
    ]
    
    ESTADO_DOCUMENTO_CHOICES = [
        ('vigente', 'Vigente'),
        ('vencido', 'Vencido'),
        ('por_vencer', 'Por Vencer (30 días)'),
    ]
    
    ESTADO_VERIFICACION_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
    ]
    
    # Relación con usuario
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='cedula_chilena'
    )
    
    # Información extraída del documento
    nombres = models.CharField(max_length=100, verbose_name="Nombres")
    apellidos = models.CharField(max_length=100, verbose_name="Apellidos")
    rut = models.CharField(max_length=12, verbose_name="RUT", unique=True)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, verbose_name="Sexo")
    nacionalidad = models.CharField(max_length=50, default="CHILENA", verbose_name="Nacionalidad")
    fecha_nacimiento = models.DateField(verbose_name="Fecha de Nacimiento")
    fecha_emision = models.DateField(verbose_name="Fecha de Emisión")
    fecha_vencimiento = models.DateField(verbose_name="Fecha de Vencimiento")
    
    # Metadatos del documento
    formato_cedula = models.CharField(
        max_length=10, 
        choices=FORMATO_CHOICES, 
        verbose_name="Formato de Cédula"
    )
    imagen_documento = models.ImageField(
        upload_to='cedulas/', 
        verbose_name="Imagen del Documento"
    )
    
    # Estados y fechas de control
    estado_documento = models.CharField(
        max_length=15, 
        choices=ESTADO_DOCUMENTO_CHOICES, 
        default='vigente',
        verbose_name="Estado del Documento"
    )
    estado_verificacion = models.CharField(
        max_length=15,
        choices=ESTADO_VERIFICACION_CHOICES,
        default='pendiente',
        verbose_name="Estado de Verificación"
    )
    
    # Campos de auditoría
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Subida")
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última Actualización")
    dias_para_vencimiento = models.IntegerField(
        null=True, 
        blank=True, 
        verbose_name="Días para Vencimiento"
    )
    
    # OCR y validación
    texto_ocr_extraido = models.TextField(
        blank=True, 
        null=True,
        verbose_name="Texto OCR Extraído"
    )
    confianza_ocr = models.FloatField(
        null=True, 
        blank=True,
        verbose_name="Confianza OCR (%)"
    )
    motivo_rechazo = models.TextField(
        blank=True, 
        null=True,
        verbose_name="Motivo de Rechazo"
    )
    
    class Meta:
        verbose_name = "Cédula Chilena"
        verbose_name_plural = "Cédulas Chilenas"
        ordering = ['-fecha_subida']
    
    def __str__(self):
        return f"{self.nombres} {self.apellidos} - {self.rut}"
    
    def save(self, *args, **kwargs):
        """
        Actualiza automáticamente el estado del documento y días para vencimiento
        """
        from datetime import date, timedelta
        
        if self.fecha_vencimiento:
            hoy = date.today()
            dias_restantes = (self.fecha_vencimiento - hoy).days
            self.dias_para_vencimiento = dias_restantes
            
            if dias_restantes < 0:
                self.estado_documento = 'vencido'
            elif dias_restantes <= 30:
                self.estado_documento = 'por_vencer'
            else:
                self.estado_documento = 'vigente'
        
        super().save(*args, **kwargs)
    
    @property
    def esta_vencido(self):
        """
        Verifica si el documento está vencido
        """
        from datetime import date
        return self.fecha_vencimiento < date.today()
    
    @property
    def por_vencer_pronto(self):
        """
        Verifica si el documento vence en los próximos 30 días
        """
        from datetime import date, timedelta
        limite = date.today() + timedelta(days=30)
        return self.fecha_vencimiento <= limite and not self.esta_vencido
    
    @property
    def nombre_completo(self):
        """
        Retorna el nombre completo
        """
        return f"{self.nombres} {self.apellidos}"


class AntecedentesPenales(models.Model):
    """
    Modelo para almacenar certificados de antecedentes penales para fines especiales
    """
    ESTADO_VERIFICACION_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
    ]
    
    TIPO_RESULTADO_CHOICES = [
        ('sin_antecedentes', 'Sin Antecedentes'),
        ('con_antecedentes', 'Con Antecedentes'),
        ('sin_anotaciones', 'Sin Anotaciones'),
    ]
    
    # Relación con usuario
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='antecedentes_penales'
    )
    
    # Información del certificado
    folio = models.CharField(max_length=20, verbose_name="Folio del Certificado", unique=True)
    codigo_verificacion = models.CharField(max_length=50, verbose_name="Código de Verificación")
    
    # Información personal extraída
    nombres = models.CharField(max_length=100, verbose_name="Nombres")
    apellidos = models.CharField(max_length=100, verbose_name="Apellidos", blank=True)
    rut_certificado = models.CharField(max_length=12, verbose_name="RUT del Certificado")
    fecha_nacimiento = models.DateField(verbose_name="Fecha de Nacimiento", null=True, blank=True)
    
    # Resultados del certificado
    registro_condenas = models.CharField(
        max_length=20, 
        choices=TIPO_RESULTADO_CHOICES, 
        default='sin_antecedentes',
        verbose_name="Registro General de Condenas"
    )
    
    registro_violencia_intrafamiliar = models.CharField(
        max_length=20, 
        choices=TIPO_RESULTADO_CHOICES, 
        default='sin_anotaciones',
        verbose_name="Registro Especial VIF"
    )
    
    # Fechas del documento
    fecha_emision = models.DateTimeField(verbose_name="Fecha de Emisión")
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Subida")
    
    # Archivo PDF
    documento_pdf = models.FileField(
        upload_to='antecedentes_penales/', 
        verbose_name="Certificado PDF",
        help_text="Certificado de antecedentes penales en formato PDF"
    )
    
    # Estado de verificación
    estado_verificacion = models.CharField(
        max_length=10, 
        choices=ESTADO_VERIFICACION_CHOICES, 
        default='pendiente',
        verbose_name="Estado de Verificación"
    )
    
    # Campos de control
    fecha_verificacion = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de Verificación")
    verificado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='antecedentes_verificados',
        verbose_name="Verificado Por"
    )
    observaciones = models.TextField(blank=True, verbose_name="Observaciones")
    
    class Meta:
        verbose_name = "Antecedentes Penales"
        verbose_name_plural = "Antecedentes Penales"
        ordering = ['-fecha_subida']
    
    def __str__(self):
        return f"Antecedentes {self.user.email} - Folio: {self.folio}"
    
    def save(self, *args, **kwargs):
        # Verificar que el documento no exceda los 30 días
        if hasattr(self, 'fecha_emision') and self.fecha_emision:
            from datetime import date, timedelta
            limite_dias = date.today() - timedelta(days=30)
            fecha_emision_date = self.fecha_emision.date() if hasattr(self.fecha_emision, 'date') else self.fecha_emision
            
            if fecha_emision_date < limite_dias:
                from django.core.exceptions import ValidationError
                raise ValidationError("El certificado no puede tener más de 30 días de antigüedad")
        
        super().save(*args, **kwargs)
    
    @property
    def esta_vigente(self):
        """
        Verifica si el certificado está dentro del plazo de 30 días
        """
        from datetime import date, timedelta
        if not self.fecha_emision:
            return False
        
        limite_dias = date.today() - timedelta(days=30)
        fecha_emision_date = self.fecha_emision.date() if hasattr(self.fecha_emision, 'date') else self.fecha_emision
        return fecha_emision_date >= limite_dias
    
    @property
    def dias_desde_emision(self):
        """
        Calcula los días desde la emisión del certificado
        """
        from datetime import date
        if not self.fecha_emision:
            return None
        
        fecha_emision_date = self.fecha_emision.date() if hasattr(self.fecha_emision, 'date') else self.fecha_emision
        return (date.today() - fecha_emision_date).days
    
    @property
    def es_apto(self):
        """
        Determina si el usuario es apto según sus antecedentes
        """
        return (self.registro_condenas == 'sin_antecedentes' and 
                self.registro_violencia_intrafamiliar == 'sin_anotaciones' and
                self.estado_verificacion == 'aprobado')
    
    @property
    def nombre_completo(self):
        """
        Retorna el nombre completo del certificado
        """
        if self.apellidos:
            return f"{self.nombres} {self.apellidos}"
        return self.nombres


# Importar modelos de soporte
from .models_soporte import (
    CategoriaTicket, PrioridadTicket, EstadoTicket, Ticket, 
    RespuestaTicket, ArchivoTicket, ConfiguracionSoporte,
    EtiquetaTicket, TicketEtiqueta, HistorialTicket
)


# =============================================
# MODELOS AVANZADOS DEL SISTEMA DE MONEDERO
# =============================================

class TransbankConfig(models.Model):
    """Configuración de Transbank para el sistema"""
    is_production = models.BooleanField(default=True, verbose_name="¿Es producción?")
    commerce_code = models.CharField(max_length=50, default="597052998672", verbose_name="Código de comercio")
    api_key = models.CharField(max_length=200, default="fe41c6f9-0541-452e-8977-81e38d22d051", verbose_name="API Key")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Configuración Transbank"
        verbose_name_plural = "Configuraciones Transbank"
    
    def __str__(self):
        return f"Config Transbank - {'Producción' if self.is_production else 'Integración'}"


class UserCardInscription(models.Model):
    """Tarjetas inscritas de usuarios para Oneclick Mall"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='card_inscriptions')
    card_token = models.CharField(max_length=100, unique=True, verbose_name="Token de tarjeta")
    card_detail = models.JSONField(default=dict, verbose_name="Detalles de la tarjeta")
    
    # Información visible de la tarjeta
    card_number = models.CharField(max_length=20, verbose_name="Últimos 4 dígitos")
    card_type = models.CharField(max_length=20, verbose_name="Tipo de tarjeta")  # credit, debit
    
    # Estado de la inscripción
    is_active = models.BooleanField(default=True, verbose_name="¿Activa?")
    is_default = models.BooleanField(default=False, verbose_name="¿Es tarjeta por defecto?")
    
    # Metadatos
    inscribed_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    transbank_response = models.JSONField(default=dict, verbose_name="Respuesta completa de Transbank")
    
    class Meta:
        verbose_name = "Tarjeta Inscrita"
        verbose_name_plural = "Tarjetas Inscritas"
        ordering = ['-inscribed_at']
    
    def __str__(self):
        return f"{self.user.email} - **** {self.card_number} ({self.card_type})"
    
    def save(self, *args, **kwargs):
        # Si esta tarjeta se marca como default, desmarcar las otras
        if self.is_default:
            UserCardInscription.objects.filter(
                user=self.user, 
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class TransactionType(models.TextChoices):
    """Tipos de transacciones del monedero"""
    CREDIT_PURCHASE = 'credit_purchase', 'Compra de Créditos'
    BOOKING_PAYMENT = 'booking_payment', 'Pago de Reserva'
    REFUND = 'refund', 'Reembolso'
    ADMIN_ADJUSTMENT = 'admin_adjustment', 'Ajuste Administrativo'
    BONUS = 'bonus', 'Bonificación'
    PROMO_CODE = 'promo_code', 'Código Promocional'


class TransactionStatus(models.TextChoices):
    """Estados de las transacciones"""
    PENDING = 'pending', 'Pendiente'
    PROCESSING = 'processing', 'Procesando'
    COMPLETED = 'completed', 'Completada'
    FAILED = 'failed', 'Fallida'
    CANCELLED = 'cancelled', 'Cancelada'
    REFUNDED = 'refunded', 'Reembolsada'


class WalletTransaction(models.Model):
    """Modelo para transacciones del monedero"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wallet_transactions')
    transaction_id = models.CharField(max_length=100, unique=True, verbose_name="ID de Transacción")
    transaction_type = models.CharField(max_length=20, choices=TransactionType.choices, verbose_name="Tipo de Transacción")
    status = models.CharField(max_length=15, choices=TransactionStatus.choices, default=TransactionStatus.PENDING, verbose_name="Estado")
    
    # Montos
    amount_clp = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="Monto en CLP")
    credits_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Créditos")
    
    # Información de Transbank
    transbank_token = models.CharField(max_length=200, null=True, blank=True, verbose_name="Token Transbank")
    transbank_buy_order = models.CharField(max_length=100, null=True, blank=True, verbose_name="Orden de Compra")
    transbank_session_id = models.CharField(max_length=100, null=True, blank=True, verbose_name="Session ID")
    transbank_response = models.JSONField(null=True, blank=True, verbose_name="Respuesta Transbank")
    
    # Oneclick Mall - Tarjeta inscrita usada
    card_inscription = models.ForeignKey(
        'UserCardInscription', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name="Tarjeta Utilizada"
    )
    payment_method = models.CharField(
        max_length=20,
        choices=[
            ('webpay', 'Webpay Plus'),
            ('oneclick', 'Oneclick Mall')
        ],
        default='webpay',
        verbose_name="Método de Pago"
    )
    
    # Metadatos
    description = models.TextField(blank=True, verbose_name="Descripción")
    metadata = models.JSONField(default=dict, blank=True, verbose_name="Metadatos")
    
    # Fechas
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Creada")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Actualizada")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Completada")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Transacción de Monedero"
        verbose_name_plural = "Transacciones de Monedero"
    
    def __str__(self):
        return f"{self.user.email} - {self.get_transaction_type_display()} - ${self.amount_clp}"
    
    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = self.generate_transaction_id()
        super().save(*args, **kwargs)
    
    def generate_transaction_id(self):
        """Genera un ID único para la transacción"""
        import uuid
        from django.utils.timezone import now
        timestamp = now().strftime('%Y%m%d%H%M%S')
        return f"TXN_{timestamp}_{str(uuid.uuid4())[:8].upper()}"


class PromoCode(models.Model):
    """Códigos promocionales para el monedero"""
    code = models.CharField(max_length=50, unique=True, verbose_name="Código")
    description = models.CharField(max_length=200, verbose_name="Descripción")
    
    # Tipo de descuento
    DISCOUNT_TYPE_CHOICES = [
        ('percentage', 'Porcentaje'),
        ('fixed_amount', 'Monto Fijo'),
        ('bonus_credits', 'Créditos Bonus'),
    ]
    discount_type = models.CharField(max_length=15, choices=DISCOUNT_TYPE_CHOICES, verbose_name="Tipo de Descuento")
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor del Descuento")
    
    # Límites
    min_purchase_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="Compra Mínima")
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name="Descuento Máximo")
    usage_limit = models.PositiveIntegerField(null=True, blank=True, verbose_name="Límite de Usos")
    usage_count = models.PositiveIntegerField(default=0, verbose_name="Usos Actuales")
    
    # Fechas
    valid_from = models.DateTimeField(verbose_name="Válido Desde")
    valid_until = models.DateTimeField(verbose_name="Válido Hasta")
    
    # Estado
    is_active = models.BooleanField(default=True, verbose_name="Activo")
    
    # Metadatos
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Código Promocional"
        verbose_name_plural = "Códigos Promocionales"
    
    def __str__(self):
        return f"{self.code} - {self.get_discount_type_display()}"
    
    def is_valid(self):
        """Verifica si el código promocional es válido"""
        from django.utils import timezone
        now = timezone.now()
        
        return (
            self.is_active and
            self.valid_from <= now <= self.valid_until and
            (self.usage_limit is None or self.usage_count < self.usage_limit)
        )
    
    def calculate_discount(self, amount):
        """Calcula el descuento aplicable"""
        if not self.is_valid() or amount < self.min_purchase_amount:
            return 0
        
        if self.discount_type == 'percentage':
            discount = amount * (self.discount_value / 100)
        elif self.discount_type == 'fixed_amount':
            discount = self.discount_value
        else:  # bonus_credits
            return self.discount_value  # Retorna créditos bonus
        
        if self.max_discount_amount:
            discount = min(discount, self.max_discount_amount)
        
        return discount


class PromoCodeUsage(models.Model):
    """Registro de uso de códigos promocionales"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    promo_code = models.ForeignKey(PromoCode, on_delete=models.CASCADE)
    transaction = models.ForeignKey(WalletTransaction, on_delete=models.CASCADE)
    discount_applied = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Descuento Aplicado")
    used_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'promo_code']
        verbose_name = "Uso de Código Promocional"
        verbose_name_plural = "Usos de Códigos Promocionales"


class CreditPackage(models.Model):
    """Paquetes de créditos disponibles para compra"""
    name = models.CharField(max_length=100, verbose_name="Nombre del Paquete")
    description = models.TextField(verbose_name="Descripción")
    credits_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Cantidad de Créditos")
    price_clp = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="Precio en CLP")
    bonus_credits = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Créditos Bonus")
    
    # Configuración visual
    is_popular = models.BooleanField(default=False, verbose_name="¿Es Popular?")
    badge_text = models.CharField(max_length=50, blank=True, verbose_name="Texto del Badge")
    color_scheme = models.CharField(max_length=20, default='primary', verbose_name="Esquema de Color")
    
    # Estado
    is_active = models.BooleanField(default=True, verbose_name="Activo")
    display_order = models.PositiveIntegerField(default=0, verbose_name="Orden de Visualización")
    
    # Fechas
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['display_order', 'price_clp']
        verbose_name = "Paquete de Créditos"
        verbose_name_plural = "Paquetes de Créditos"
    
    def __str__(self):
        return f"{self.name} - {self.credits_amount} créditos"
    
    @property
    def total_credits(self):
        """Créditos totales incluyendo bonus"""
        return self.credits_amount + self.bonus_credits
    
    @property
    def value_per_credit(self):
        """Valor por crédito en CLP"""
        if self.total_credits > 0:
            return self.price_clp / self.total_credits
        return 0


# Extender el modelo UserWallet existente
class UserWalletExtended(models.Model):
    """Extensión del modelo UserWallet para características avanzadas"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wallet_extended')
    
    # Estadísticas
    total_credits_purchased = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Total Créditos Comprados")
    total_amount_spent = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="Total Gastado CLP")
    total_credits_used = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Total Créditos Usados")
    
    # Configuraciones
    auto_recharge_enabled = models.BooleanField(default=False, verbose_name="Recarga Automática")
    auto_recharge_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=10, verbose_name="Umbral de Recarga")
    auto_recharge_amount = models.DecimalField(max_digits=10, decimal_places=2, default=50, verbose_name="Monto de Recarga")
    
    # Notificaciones
    low_balance_notifications = models.BooleanField(default=True, verbose_name="Notificar Saldo Bajo")
    transaction_notifications = models.BooleanField(default=True, verbose_name="Notificar Transacciones")
    
    # Fechas
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Monedero Extendido"
        verbose_name_plural = "Monederos Extendidos"
    
    def __str__(self):
        return f"Wallet Extended - {self.user.email}"


# ========================================
# MODELOS DE FACTURACIÓN Y PAGOS
# ========================================

class PaymentMethod(models.Model):
    """Métodos de pago guardados del usuario"""
    CARD_TYPE_CHOICES = [
        ('visa', 'Visa'),
        ('mastercard', 'Mastercard'),
        ('amex', 'American Express'),
        ('other', 'Otra'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payment_methods')
    card_type = models.CharField(max_length=20, choices=CARD_TYPE_CHOICES, default='visa')
    last_four = models.CharField(max_length=4, verbose_name="Últimos 4 dígitos")
    cardholder_name = models.CharField(max_length=200, verbose_name="Nombre en la tarjeta")
    expiry_month = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    expiry_year = models.PositiveIntegerField()
    
    # Transbank OneClick Token (si aplica)
    oneclick_token = models.CharField(max_length=255, blank=True, null=True)
    
    # Metadata
    is_default = models.BooleanField(default=False, verbose_name="Método por defecto")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Método de Pago"
        verbose_name_plural = "Métodos de Pago"
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f"{self.get_card_type_display()} ****{self.last_four}"
    
    def is_expired(self):
        """Verifica si la tarjeta está vencida"""
        from datetime import datetime
        now = datetime.now()
        return (self.expiry_year < now.year) or (self.expiry_year == now.year and self.expiry_month < now.month)


class Invoice(models.Model):
    """Facturas generadas por servicios"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('paid', 'Pagada'),
        ('failed', 'Fallida'),
        ('refunded', 'Reembolsada'),
        ('cancelled', 'Cancelada'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='invoices')
    invoice_number = models.CharField(max_length=50, unique=True, verbose_name="Número de Factura")
    
    # Montos
    subtotal = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="Subtotal CLP")
    tax = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="IVA CLP")
    total = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="Total CLP")
    
    # Estado
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Descripción
    description = models.TextField(verbose_name="Descripción del servicio")
    service_type = models.CharField(max_length=100, blank=True, verbose_name="Tipo de Servicio")
    
    # Método de pago utilizado
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Transacción
    transaction_id = models.CharField(max_length=255, blank=True, null=True, verbose_name="ID de Transacción")
    
    # Fechas
    issued_date = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Emisión")
    due_date = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de Vencimiento")
    paid_date = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de Pago")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Factura"
        verbose_name_plural = "Facturas"
        ordering = ['-issued_date']
    
    def __str__(self):
        return f"Factura {self.invoice_number} - {self.user.email}"
    
    def save(self, *args, **kwargs):
        # Generar número de factura si no existe
        if not self.invoice_number:
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            self.invoice_number = f"INV-{timestamp}-{self.user.id}"
        super().save(*args, **kwargs)


class BillingInfo(models.Model):
    """Información de facturación del usuario"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='billing_info')
    
    # Email de facturación
    billing_email = models.EmailField(verbose_name="Email de Facturación")
    
    # Información de empresa (opcional)
    company_name = models.CharField(max_length=200, blank=True, verbose_name="Nombre de Empresa")
    company_rut = models.CharField(max_length=20, blank=True, verbose_name="RUT de Empresa")
    company_address = models.CharField(max_length=255, blank=True, verbose_name="Dirección de Empresa")
    company_city = models.CharField(max_length=100, blank=True, verbose_name="Ciudad")
    company_phone = models.CharField(max_length=20, blank=True, verbose_name="Teléfono de Empresa")
    
    # Fechas
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Información de Facturación"
        verbose_name_plural = "Información de Facturación"
    
    def __str__(self):
        return f"Billing - {self.user.email}"


class Subscription(models.Model):
    """Planes de suscripción para hosts"""
    PLAN_CHOICES = [
        ('free', 'Gratis'),
        ('basic', 'Básico'),
        ('premium', 'Premium'),
        ('enterprise', 'Empresarial'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Activo'),
        ('cancelled', 'Cancelado'),
        ('expired', 'Expirado'),
        ('trial', 'Prueba'),
    ]
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription')
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default='free')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Precios
    monthly_price = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="Precio Mensual CLP")
    
    # Fechas
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(null=True, blank=True)
    trial_end_date = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    auto_renew = models.BooleanField(default=True, verbose_name="Renovación Automática")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Suscripción"
        verbose_name_plural = "Suscripciones"
    
    def __str__(self):
        return f"{self.user.email} - Plan {self.get_plan_display()}"
    
    def is_active(self):
        """Verifica si la suscripción está activa"""
        if self.status != 'active':
            return False
        if self.end_date and timezone.now() > self.end_date:
            return False
        return True


# ========================================
# MODELOS PARA CONTENIDO DINÁMICO
# ========================================

class Testimonio(models.Model):
    """Testimonios de clientes satisfechos"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='testimonios')
    nombre = models.CharField(max_length=200, verbose_name="Nombre del Cliente")
    avatar = models.ImageField(upload_to='testimonios/avatars/', null=True, blank=True, verbose_name="Foto del Cliente")
    servicio = models.CharField(max_length=100, verbose_name="Servicio Utilizado", blank=True)
    calificacion = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Calificación (1-5)")
    comentario = models.TextField(verbose_name="Comentario")
    mascota_nombre = models.CharField(max_length=100, verbose_name="Nombre de la Mascota", blank=True)
    mascota_tipo = models.CharField(max_length=50, verbose_name="Tipo de Mascota", blank=True)
    ubicacion = models.CharField(max_length=100, verbose_name="Ubicación", blank=True)
    fecha = models.DateField(auto_now_add=True, verbose_name="Fecha del Testimonio")
    destacado = models.BooleanField(default=False, verbose_name="Destacar en portada")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Testimonio"
        verbose_name_plural = "Testimonios"
        ordering = ['-destacado', '-fecha']
    
    def __str__(self):
        return f"{self.nombre} - {self.calificacion}★"


class BlogPost(models.Model):
    """Posts del blog de ABCPet"""
    CATEGORIA_CHOICES = [
        ('cuidados', 'Cuidados de Mascotas'),
        ('salud', 'Salud y Bienestar'),
        ('entrenamiento', 'Entrenamiento'),
        ('nutricion', 'Nutrición'),
        ('noticias', 'Noticias ABCPet'),
        ('consejos', 'Consejos y Tips'),
        ('historias', 'Historias de Éxito'),
    ]
    
    titulo = models.CharField(max_length=300, verbose_name="Título")
    slug = models.SlugField(max_length=300, unique=True, verbose_name="URL Slug")
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='blog_posts')
    categoria = models.CharField(max_length=50, choices=CATEGORIA_CHOICES, verbose_name="Categoría")
    resumen = models.TextField(max_length=300, verbose_name="Resumen")
    contenido = models.TextField(verbose_name="Contenido")
    imagen_portada = models.ImageField(upload_to='blog/portadas/', verbose_name="Imagen de Portada")
    tags = models.CharField(max_length=200, verbose_name="Tags (separados por coma)", blank=True)
    vistas = models.IntegerField(default=0, verbose_name="Número de Vistas")
    destacado = models.BooleanField(default=False, verbose_name="Destacar en portada")
    publicado = models.BooleanField(default=False, verbose_name="Publicado")
    fecha_publicacion = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de Publicación")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Post del Blog"
        verbose_name_plural = "Posts del Blog"
        ordering = ['-fecha_publicacion']
    
    def __str__(self):
        return self.titulo
    
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('blog_detail', args=[self.slug])


class AppMovilDownload(models.Model):
    """Registro de descargas de la app móvil"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    plataforma = models.CharField(max_length=20, choices=[('ios', 'iOS'), ('android', 'Android')])
    version = models.CharField(max_length=20, verbose_name="Versión de la App")
    fecha_descarga = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Descarga de App"
        verbose_name_plural = "Descargas de App"
    
    def __str__(self):
        return f"{self.plataforma} - {self.fecha_descarga.strftime('%Y-%m-%d')}"


class PreguntaFrecuente(models.Model):
    """FAQ - Preguntas Frecuentes"""
    CATEGORIA_CHOICES = [
        ('general', 'General'),
        ('reservas', 'Reservas y Pagos'),
        ('dueños', 'Para Dueños de Mascotas'),
        ('cuidadores', 'Para Cuidadores'),
        ('seguridad', 'Seguridad'),
        ('app', 'App Móvil'),
    ]
    
    categoria = models.CharField(max_length=50, choices=CATEGORIA_CHOICES, verbose_name="Categoría")
    pregunta = models.TextField(verbose_name="Pregunta")
    respuesta = models.TextField(verbose_name="Respuesta")
    orden = models.IntegerField(default=0, verbose_name="Orden de Visualización")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    vistas = models.IntegerField(default=0, verbose_name="Número de Vistas")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Pregunta Frecuente"
        verbose_name_plural = "Preguntas Frecuentes"
        ordering = ['categoria', 'orden']
    
    def __str__(self):
        return f"{self.get_categoria_display()}: {self.pregunta[:50]}..."

