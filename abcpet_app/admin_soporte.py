# ========================================
# CONFIGURACIÓN DJANGO ADMIN - SISTEMA DE SOPORTE
# ========================================

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.contrib.admin import SimpleListFilter
from django.utils.safestring import mark_safe
from django.utils import timezone
from datetime import timedelta
from .models_soporte import (
    Ticket, RespuestaTicket, ConfiguracionSoporte, CategoriaTicket, 
    PrioridadTicket, EstadoTicket, ArchivoTicket, HistorialTicket
)

class RespuestaTicketInline(admin.TabularInline):
    model = RespuestaTicket
    extra = 0
    readonly_fields = ('fecha_creacion', 'ip_origen')
    fields = ('autor', 'contenido', 'tipo', 'es_privada', 'fecha_creacion')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('autor')

class ArchivoTicketInline(admin.TabularInline):
    model = ArchivoTicket
    extra = 0
    readonly_fields = ('nombre_original', 'tipo_mime', 'tamaño', 'fecha_subida', 'subido_por')
    fields = ('archivo', 'nombre_original', 'tipo_mime', 'tamaño', 'fecha_subida')

class HistorialTicketInline(admin.TabularInline):
    model = HistorialTicket
    extra = 0
    readonly_fields = ('fecha', 'accion', 'descripcion', 'usuario', 'valor_anterior', 'valor_nuevo')
    fields = ('fecha', 'accion', 'descripcion', 'usuario', 'valor_anterior', 'valor_nuevo')

class TicketPrioridadFilter(SimpleListFilter):
    title = 'Prioridade'
    parameter_name = 'prioridad'

    def lookups(self, request, model_admin):
        return (
            ('alta', 'Alta'),
            ('media', 'Media'),
            ('baja', 'Baja'),
            ('urgente', 'Urgente'),
        )

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(prioridad__nombre=self.value())

class TicketEstadoFilter(SimpleListFilter):
    title = 'Estado'
    parameter_name = 'estado'

    def lookups(self, request, model_admin):
        return (
            ('abierto', 'Abierto'),
            ('en_proceso', 'En Proceso'),
            ('esperando_respuesta', 'Esperando Respuesta'),
            ('resuelto', 'Resuelto'),
            ('cerrado', 'Cerrado'),
        )

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(estado__nombre=self.value())

class TicketTiempoFilter(SimpleListFilter):
    title = 'Tiempo sin respuesta'
    parameter_name = 'tiempo_respuesta'

    def lookups(self, request, model_admin):
        return (
            ('vencido', 'Vencido (>24h)'),
            ('urgente', 'Urgente (>8h)'),
            ('normal', 'Normal (<8h)'),
        )

    def queryset(self, request, queryset):
        now = timezone.now()
        if self.value() == 'vencido':
            return queryset.filter(
                fecha_creacion__lt=now - timedelta(hours=24),
                fecha_primera_respuesta__isnull=True
            )
        elif self.value() == 'urgente':
            return queryset.filter(
                fecha_creacion__lt=now - timedelta(hours=8),
                fecha_primera_respuesta__isnull=True
            )
        elif self.value() == 'normal':
            return queryset.filter(
                fecha_creacion__gte=now - timedelta(hours=8)
            )

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = [
        'numero_ticket', 'usuario_display', 'asunto_truncado', 'categoria', 
        'prioridad_badge', 'estado_badge', 'asignado_display', 
        'tiempo_respuesta', 'fecha_creacion'
    ]
    list_filter = [
        TicketEstadoFilter, TicketPrioridadFilter, TicketTiempoFilter,
        'categoria', 'fecha_creacion', 'asignado_a'
    ]
    search_fields = [
        'numero_ticket', 'asunto', 'descripcion', 
        'usuario__username', 'usuario__email', 'usuario__first_name', 'usuario__last_name'
    ]
    readonly_fields = [
        'numero_ticket', 'fecha_creacion', 'fecha_actualizacion', 
        'ip_origen', 'user_agent', 'tiempo_primera_respuesta_display',
        'tiempo_resolucion_display', 'calificacion_display'
    ]
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('numero_ticket', 'usuario', 'asunto', 'descripcion')
        }),
        ('Clasificación', {
            'fields': ('categoria', 'prioridad', 'estado', 'asignado_a')
        }),
        ('Configuración', {
            'fields': ('notificaciones_email', 'notificaciones_push')
        }),
        ('Métricas', {
            'fields': (
                'tiempo_primera_respuesta_display',
                'tiempo_resolucion_display',
                'calificacion_display'
            ),
            'classes': ('collapse',)
        }),
        ('Metadatos', {
            'fields': (
                'fecha_creacion', 'fecha_actualizacion',
                'ip_origen', 'user_agent'
            ),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [RespuestaTicketInline, ArchivoTicketInline, HistorialTicketInline]
    
    actions = [
        'asignar_a_mi', 'marcar_como_en_proceso', 
        'marcar_como_resuelto', 'exportar_tickets'
    ]
    
    def usuario_display(self, obj):
        return f"{obj.usuario.get_full_name() or obj.usuario.username}"
    usuario_display.short_description = 'Usuario'
    
    def asunto_truncado(self, obj):
        return obj.asunto[:50] + '...' if len(obj.asunto) > 50 else obj.asunto
    asunto_truncado.short_description = 'Asunto'
    
    def prioridad_badge(self, obj):
        colors = {
            'baja': 'success',
            'media': 'warning', 
            'alta': 'danger',
            'urgente': 'dark'
        }
        color = colors.get(obj.prioridad.nombre, 'secondary')
        return format_html(
            '<span class="badge badge-{}" style="background-color: {};">{}</span>',
            color, obj.prioridad.color, obj.prioridad.get_nombre_display()
        )
    prioridad_badge.short_description = 'Prioridad'
    
    def estado_badge(self, obj):
        return format_html(
            '<span class="badge" style="background-color: {}; color: white;"><i class="{}"></i> {}</span>',
            obj.estado.color, obj.estado.icono, obj.estado.get_nombre_display()
        )
    estado_badge.short_description = 'Estado'
    
    def asignado_display(self, obj):
        if obj.asignado_a:
            return obj.asignado_a.get_full_name() or obj.asignado_a.username
        return '-'
    asignado_display.short_description = 'Asignado a'
    
    def tiempo_respuesta(self, obj):
        if obj.fecha_primera_respuesta:
            delta = obj.fecha_primera_respuesta - obj.fecha_creacion
            horas = int(delta.total_seconds() / 3600)
            if horas < 1:
                minutos = int(delta.total_seconds() / 60)
                return f"{minutos}m"
            return f"{horas}h"
        else:
            delta = timezone.now() - obj.fecha_creacion
            horas = int(delta.total_seconds() / 3600)
            if horas > 24:
                return format_html('<span style="color: red; font-weight: bold;">{}h</span>', horas)
            elif horas > 8:
                return format_html('<span style="color: orange; font-weight: bold;">{}h</span>', horas)
            return f"{horas}h"
    tiempo_respuesta.short_description = 'Tiempo Respuesta'
    
    def tiempo_primera_respuesta_display(self, obj):
        if obj.fecha_primera_respuesta:
            delta = obj.fecha_primera_respuesta - obj.fecha_creacion
            return f"{delta.total_seconds() / 3600:.1f} horas"
        return "Sin respuesta"
    tiempo_primera_respuesta_display.short_description = 'Tiempo Primera Respuesta'
    
    def tiempo_resolucion_display(self, obj):
        if obj.fecha_resolucion:
            delta = obj.fecha_resolucion - obj.fecha_creacion
            return f"{delta.total_seconds() / 3600:.1f} horas"
        return "No resuelto"
    tiempo_resolucion_display.short_description = 'Tiempo Resolución'
    
    def calificacion_display(self, obj):
        if obj.calificacion:
            stars = '⭐' * obj.calificacion
            return f"{stars} ({obj.calificacion}/5)"
        return "Sin calificar"
    calificacion_display.short_description = 'Calificación'
    
    def asignar_a_mi(self, request, queryset):
        count = queryset.update(asignado_a=request.user)
        self.message_user(request, f'{count} tickets asignados a ti.')
    asignar_a_mi.short_description = 'Asignar tickets seleccionados a mí'
    
    def marcar_como_en_proceso(self, request, queryset):
        estado, created = EstadoTicket.objects.get_or_create(
            nombre='en_proceso',
            defaults={
                'descripcion': 'Ticket en proceso',
                'icono': 'fas fa-cog',
                'color': 'primary'
            }
        )
        count = queryset.update(estado=estado)
        self.message_user(request, f'{count} tickets marcados como en proceso.')
    marcar_como_en_proceso.short_description = 'Marcar como en proceso'
    
    def marcar_como_resuelto(self, request, queryset):
        estado, created = EstadoTicket.objects.get_or_create(
            nombre='resuelto',
            defaults={
                'descripcion': 'Ticket resuelto',
                'icono': 'fas fa-check',
                'color': 'success',
                'es_final': True
            }
        )
        ahora = timezone.now()
        for ticket in queryset:
            ticket.estado = estado
            if not ticket.fecha_resolucion:
                ticket.fecha_resolucion = ahora
            ticket.save()
        
        count = queryset.count()
        self.message_user(request, f'{count} tickets marcados como resueltos.')
    marcar_como_resuelto.short_description = 'Marcar como resuelto'

@admin.register(RespuestaTicket)
class RespuestaTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_link', 'autor', 'tipo', 'es_privada', 'fecha_creacion']
    list_filter = ['tipo', 'es_privada', 'fecha_creacion']
    search_fields = ['ticket__numero_ticket', 'contenido', 'autor__username']
    readonly_fields = ['fecha_creacion', 'ip_origen']
    
    def ticket_link(self, obj):
        url = reverse('admin:abcpet_app_ticket_change', args=[obj.ticket.id])
        return format_html('<a href="{}">{}</a>', url, obj.ticket.numero_ticket)
    ticket_link.short_description = 'Ticket'

@admin.register(CategoriaTicket)
class CategoriaTicketAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'icono_display', 'tiempo_respuesta', 'activa', 'orden']
    list_filter = ['activa']
    search_fields = ['nombre', 'descripcion']
    ordering = ['orden']
    
    def icono_display(self, obj):
        return format_html('<i class="{}"></i> {}', obj.icono, obj.nombre)
    icono_display.short_description = 'Categoría'

@admin.register(PrioridadTicket)
class PrioridadTicketAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'color_display', 'orden']
    search_fields = ['nombre', 'descripcion']
    ordering = ['orden']
    
    def color_display(self, obj):
        return format_html(
            '<span class="badge" style="background-color: gray; color: white;">{}</span>',
            obj.get_nombre_display()
        )
    color_display.short_description = 'Prioridad'

@admin.register(EstadoTicket)
class EstadoTicketAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'estado_display', 'es_final', 'orden']
    list_filter = ['es_final']
    search_fields = ['nombre', 'descripcion']
    ordering = ['orden']
    
    def estado_display(self, obj):
        return format_html(
            '<span style="color: {};"><i class="{}"></i> {}</span>',
            obj.color, obj.icono, obj.get_nombre_display()
        )
    estado_display.short_description = 'Estado'

@admin.register(ArchivoTicket)
class ArchivoTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_link', 'nombre_original', 'tipo_mime', 'tamaño_display', 'fecha_subida']
    list_filter = ['tipo_mime', 'fecha_subida']
    search_fields = ['nombre_original', 'ticket__numero_ticket']
    readonly_fields = ['tamaño', 'tipo_mime', 'fecha_subida']
    
    def ticket_link(self, obj):
        url = reverse('admin:abcpet_app_ticket_change', args=[obj.ticket.id])
        return format_html('<a href="{}">{}</a>', url, obj.ticket.numero_ticket)
    ticket_link.short_description = 'Ticket'
    
    def tamaño_display(self, obj):
        if obj.tamaño > 1024*1024:
            return f"{obj.tamaño / (1024*1024):.1f} MB"
        elif obj.tamaño > 1024:
            return f"{obj.tamaño / 1024:.1f} KB"
        return f"{obj.tamaño} bytes"
    tamaño_display.short_description = 'Tamaño'

@admin.register(HistorialTicket)
class HistorialTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_link', 'accion', 'usuario', 'fecha']
    list_filter = ['accion', 'fecha']
    search_fields = ['ticket__numero_ticket', 'descripcion', 'usuario__username']
    readonly_fields = ['fecha']
    
    def ticket_link(self, obj):
        url = reverse('admin:abcpet_app_ticket_change', args=[obj.ticket.id])
        return format_html('<a href="{}">{}</a>', url, obj.ticket.numero_ticket)
    ticket_link.short_description = 'Ticket'

@admin.register(ConfiguracionSoporte)
class ConfiguracionSoporteAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'email_nuevo_ticket', 'email_respuesta_agente', 'push_urgente']
    list_filter = ['email_nuevo_ticket', 'email_respuesta_agente', 'push_urgente']
    search_fields = ['usuario__username', 'usuario__email']
    
    fieldsets = (
        ('Usuario', {
            'fields': ('usuario',)
        }),
        ('Notificaciones por Email', {
            'fields': (
                'email_nuevo_ticket', 'email_respuesta_agente',
                'email_cambio_estado', 'email_ticket_resuelto',
                'email_recordatorio'
            )
        }),
        ('Notificaciones Push', {
            'fields': ('push_urgente', 'push_recordatorio')
        }),
        ('Configuración de Contacto', {
            'fields': ('dias_contacto', 'horario_contacto_inicio', 'horario_contacto_fin'),
            'classes': ('collapse',)
        }),
    )

# Personalizar el título del admin
admin.site.site_header = "ABC Pet - Sistema de Soporte"
admin.site.site_title = "Soporte Admin"
admin.site.index_title = "Panel de Administración de Soporte"
