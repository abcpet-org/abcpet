from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from django.utils import timezone
import uuid

class CategoriaTicket(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField()
    tiempo_respuesta = models.CharField(max_length=100)
    icono = models.CharField(max_length=50, default='fas fa-question')
    color = models.CharField(max_length=20, default='primary')
    activa = models.BooleanField(default=True)
    orden = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = "Categoría de Ticket"
        verbose_name_plural = "Categorías de Tickets"
        ordering = ['orden', 'nombre']
    
    def __str__(self):
        return self.nombre

class PrioridadTicket(models.Model):
    COLORES = [
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
        ('urgente', 'Urgente')
    ]
    
    nombre = models.CharField(max_length=20, choices=COLORES, unique=True)
    descripcion = models.CharField(max_length=100)
    orden = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = "Prioridad de Ticket"
        verbose_name_plural = "Prioridades de Tickets"
        ordering = ['orden']
    
    def __str__(self):
        return self.get_nombre_display()

class EstadoTicket(models.Model):
    ESTADOS = [
        ('abierto', 'Abierto'),
        ('en_proceso', 'En Proceso'),
        ('esperando_respuesta', 'Esperando Respuesta'),
        ('resuelto', 'Resuelto'),
        ('cerrado', 'Cerrado'),
        ('cancelado', 'Cancelado')
    ]
    
    nombre = models.CharField(max_length=30, choices=ESTADOS, unique=True)
    descripcion = models.CharField(max_length=100)
    icono = models.CharField(max_length=50, default='fas fa-circle')
    color = models.CharField(max_length=20, default='neutral')
    es_final = models.BooleanField(default=False, help_text="Si es un estado final (cerrado, resuelto, etc.)")
    orden = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = "Estado de Ticket"
        verbose_name_plural = "Estados de Tickets"
        ordering = ['orden']
    
    def __str__(self):
        return self.get_nombre_display()

class Ticket(models.Model):
    # Identificación
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero_ticket = models.CharField(max_length=20, unique=True, blank=True)
    
    # Usuario que crea el ticket
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    # Clasificación
    categoria = models.ForeignKey(CategoriaTicket, on_delete=models.CASCADE)
    prioridad = models.ForeignKey(PrioridadTicket, on_delete=models.CASCADE)
    estado = models.ForeignKey(EstadoTicket, on_delete=models.CASCADE)
    
    # Contenido
    asunto = models.CharField(max_length=200)
    descripcion = models.TextField()
    
    # Asignación
    asignado_a = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='tickets_asignados',
        limit_choices_to={'is_staff': True}
    )
    
    # Fechas
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    fecha_primera_respuesta = models.DateTimeField(null=True, blank=True)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)
    fecha_cierre = models.DateTimeField(null=True, blank=True)
    
    # Configuraciones
    notificaciones_email = models.BooleanField(default=True)
    notificaciones_sms = models.BooleanField(default=False)
    
    # Metadatos
    ip_origen = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Rating del soporte (después de cerrado)
    calificacion = models.IntegerField(null=True, blank=True, choices=[(i, i) for i in range(1, 6)])
    comentario_calificacion = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Ticket de Soporte"
        verbose_name_plural = "Tickets de Soporte"
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['usuario', 'estado']),
            models.Index(fields=['categoria', 'estado']),
            models.Index(fields=['asignado_a', 'estado']),
            models.Index(fields=['fecha_creacion']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.numero_ticket:
            # Generar número de ticket único
            year = timezone.now().year
            count = Ticket.objects.filter(fecha_creacion__year=year).count() + 1
            self.numero_ticket = f"TK-{year}-{count:05d}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.numero_ticket} - {self.asunto[:50]}"
    
    @property
    def tiempo_transcurrido(self):
        """Tiempo desde la creación del ticket"""
        delta = timezone.now() - self.fecha_creacion
        
        if delta.days > 0:
            return f"{delta.days} días"
        elif delta.seconds > 3600:
            horas = delta.seconds // 3600
            return f"{horas} horas"
        else:
            minutos = delta.seconds // 60
            return f"{minutos} minutos"
    
    @property
    def esta_vencido(self):
        """Determina si el ticket está vencido según la categoría"""
        if self.estado.es_final:
            return False
            
        delta = timezone.now() - self.fecha_creacion
        
        # Definir tiempos límite por categoría (en horas)
        limites = {
            'emergencia': 0.5,  # 30 minutos
            'mascota': 1,       # 1 hora
            'cuenta': 2,        # 2 horas
            'reservas': 4,      # 4 horas
            'plataforma': 6,    # 6 horas
            'sugerencia': 72    # 3 días
        }
        
        limite_horas = limites.get(self.categoria.nombre.lower(), 24)
        return delta.total_seconds() > (limite_horas * 3600)

class RespuestaTicket(models.Model):
    TIPOS = [
        ('usuario', 'Respuesta de Usuario'),
        ('agente', 'Respuesta de Agente'),
        ('sistema', 'Mensaje del Sistema'),
        ('nota_interna', 'Nota Interna')
    ]
    
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='respuestas')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPOS, default='usuario')
    
    contenido = models.TextField()
    es_privada = models.BooleanField(default=False, help_text="Solo visible para el equipo de soporte")
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_edicion = models.DateTimeField(null=True, blank=True)
    editado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='respuestas_editadas'
    )
    
    # Metadatos
    ip_origen = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Respuesta de Ticket"
        verbose_name_plural = "Respuestas de Tickets"
        ordering = ['fecha_creacion']
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        # Actualizar fecha de primera respuesta del ticket si es la primera respuesta del agente
        if self.tipo == 'agente' and not self.ticket.fecha_primera_respuesta:
            self.ticket.fecha_primera_respuesta = self.fecha_creacion
            self.ticket.save(update_fields=['fecha_primera_respuesta'])
        
        # Actualizar fecha de actualización del ticket
        self.ticket.fecha_actualizacion = self.fecha_creacion
        self.ticket.save(update_fields=['fecha_actualizacion'])
    
    def __str__(self):
        return f"Respuesta de {self.autor.get_full_name() or self.autor.username} - {self.ticket.numero_ticket}"

class ArchivoTicket(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='archivos')
    respuesta = models.ForeignKey(
        RespuestaTicket, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='archivos'
    )
    
    archivo = models.FileField(upload_to='tickets/archivos/%Y/%m/')
    nombre_original = models.CharField(max_length=255)
    tipo_mime = models.CharField(max_length=100, blank=True)
    tamaño = models.IntegerField(help_text="Tamaño en bytes")
    
    subido_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    fecha_subida = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Archivo de Ticket"
        verbose_name_plural = "Archivos de Tickets"
        ordering = ['-fecha_subida']
    
    def __str__(self):
        return f"{self.nombre_original} - {self.ticket.numero_ticket}"
    
    @property
    def tamaño_legible(self):
        """Convierte el tamaño a formato legible"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if self.tamaño < 1024.0:
                return f"{self.tamaño:.1f} {unit}"
            self.tamaño /= 1024.0
        return f"{self.tamaño:.1f} TB"

class ConfiguracionSoporte(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='config_soporte')
    
    # Notificaciones Email
    email_nuevo_ticket = models.BooleanField(default=True)
    email_respuesta_agente = models.BooleanField(default=True)
    email_cambio_estado = models.BooleanField(default=True)
    email_ticket_resuelto = models.BooleanField(default=True)
    email_recordatorio = models.BooleanField(default=True)
    
    # Notificaciones Push
    push_urgente = models.BooleanField(default=True)
    push_todas_respuestas = models.BooleanField(default=False)
    
    # Notificaciones SMS
    sms_emergencia = models.BooleanField(default=False)
    telefono_sms = models.CharField(max_length=20, blank=True)
    
    # Preferencias de tiempo
    hora_inicio_contacto = models.TimeField(default='09:00')
    hora_fin_contacto = models.TimeField(default='18:00')
    dias_contacto = models.CharField(
        max_length=20, 
        default='1,2,3,4,5',  # Lunes a Viernes
        help_text="Días de la semana separados por comas (1=Lunes, 7=Domingo)"
    )
    
    # Idioma
    IDIOMAS = [
        ('es', 'Español'),
        ('en', 'English'),
        ('pt', 'Português')
    ]
    idioma_soporte = models.CharField(max_length=5, choices=IDIOMAS, default='es')
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Configuración de Soporte"
        verbose_name_plural = "Configuraciones de Soporte"
    
    def __str__(self):
        return f"Configuración de {self.usuario.get_full_name() or self.usuario.username}"

class EtiquetaTicket(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=20, default='primary')
    descripcion = models.CharField(max_length=100, blank=True)
    
    class Meta:
        verbose_name = "Etiqueta de Ticket"
        verbose_name_plural = "Etiquetas de Tickets"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre

# Tabla intermedia para etiquetas de tickets
class TicketEtiqueta(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE)
    etiqueta = models.ForeignKey(EtiquetaTicket, on_delete=models.CASCADE)
    agregada_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    fecha_agregada = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['ticket', 'etiqueta']
        verbose_name = "Etiqueta de Ticket"
        verbose_name_plural = "Etiquetas de Tickets"

class HistorialTicket(models.Model):
    ACCIONES = [
        ('creado', 'Ticket Creado'),
        ('asignado', 'Ticket Asignado'),
        ('reasignado', 'Ticket Reasignado'),
        ('estado_cambiado', 'Estado Cambiado'),
        ('prioridad_cambiada', 'Prioridad Cambiada'),
        ('respuesta_agregada', 'Respuesta Agregada'),
        ('archivo_agregado', 'Archivo Agregado'),
        ('etiqueta_agregada', 'Etiqueta Agregada'),
        ('etiqueta_removida', 'Etiqueta Removida'),
        ('cerrado', 'Ticket Cerrado'),
        ('reabierto', 'Ticket Reabierto'),
        ('calificado', 'Ticket Calificado')
    ]
    
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='historial')
    accion = models.CharField(max_length=30, choices=ACCIONES)
    descripcion = models.TextField()
    
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)
    
    # Campos para almacenar valores anteriores y nuevos
    valor_anterior = models.TextField(blank=True)
    valor_nuevo = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Historial de Ticket"
        verbose_name_plural = "Historiales de Tickets"
        ordering = ['-fecha']
    
    def __str__(self):
        return f"{self.ticket.numero_ticket} - {self.get_accion_display()}"
