from django.contrib import admin
from .models.progreso import ProgresoRegistroHost
from .models.servicios import (
    ConfiguracionHospedaje,
    ConfiguracionCuidadoCasa,
    ConfiguracionVisitas,
    ConfiguracionGuarderia,
    ConfiguracionPaseos,
    ConfiguracionEntrenamiento
)
from .models.perfil import InformacionBasicaHost, FotoGaleriaHost, MascotaHost
from .models.verificacion import TestimonioHost, VerificacionHost
from .models.solicitudes import SolicitudReserva


@admin.register(ProgresoRegistroHost)
class ProgresoRegistroHostAdmin(admin.ModelAdmin):
    list_display = ['user', 'estado_actual', 'porcentaje_completado', 'fecha_actualizacion']
    list_filter = ['estado_actual', 'fecha_inicio', 'fecha_actualizacion']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['fecha_inicio', 'fecha_actualizacion', 'porcentaje_completado']


@admin.register(ConfiguracionHospedaje)
class ConfiguracionHospedajeAdmin(admin.ModelAdmin):
    list_display = ['user', 'tarifa_base_noche', 'max_mascotas', 'tiene_jardin_patio']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']


@admin.register(ConfiguracionCuidadoCasa)
class ConfiguracionCuidadoCasaAdmin(admin.ModelAdmin):
    list_display = ['user', 'tarifa_base_noche', 'max_mascotas']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']


@admin.register(ConfiguracionVisitas)
class ConfiguracionVisitasAdmin(admin.ModelAdmin):
    list_display = ['user', 'tarifa_por_visita', 'duracion_visita', 'max_visitas_dia']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']


@admin.register(ConfiguracionGuarderia)
class ConfiguracionGuarderiaAdmin(admin.ModelAdmin):
    list_display = ['user', 'tarifa_base_dia', 'horario_inicio', 'horario_fin', 'max_mascotas']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']


@admin.register(ConfiguracionPaseos)
class ConfiguracionPaseosAdmin(admin.ModelAdmin):
    list_display = ['user', 'tarifa_base_paseo', 'duracion_paseo', 'max_perros_paseo']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']


@admin.register(ConfiguracionEntrenamiento)
class ConfiguracionEntrenamientoAdmin(admin.ModelAdmin):
    list_display = ['user', 'tarifa_base_sesion', 'duracion_sesion', 'anos_experiencia']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']


@admin.register(InformacionBasicaHost)
class InformacionBasicaHostAdmin(admin.ModelAdmin):
    list_display = ['user', 'titulo_perfil', 'comuna', 'anos_experiencia']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'comuna']


@admin.register(FotoGaleriaHost)
class FotoGaleriaHostAdmin(admin.ModelAdmin):
    list_display = ['user', 'titulo', 'es_foto_principal', 'orden', 'fecha_subida']
    list_filter = ['es_foto_principal', 'fecha_subida']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']


@admin.register(MascotaHost)
class MascotaHostAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'user', 'tipo', 'raza', 'edad', 'tamano']
    list_filter = ['tipo', 'tamano']
    search_fields = ['nombre', 'user__email', 'user__first_name', 'user__last_name']


@admin.register(TestimonioHost)
class TestimonioHostAdmin(admin.ModelAdmin):
    list_display = ['user', 'nombre_referencia', 'verificado', 'fecha_creacion']
    list_filter = ['verificado', 'fecha_creacion']
    search_fields = ['user__email', 'nombre_referencia']


@admin.register(VerificacionHost)
class VerificacionHostAdmin(admin.ModelAdmin):
    list_display = [
        'user', 
        'verificacion_identidad_estado',
        'solicitud_enviada',
        'fee_promocion_activa',
        'calificacion_riesgo',
        'hogar_certificado_veterinaria',
        'verificacion_completa'
    ]
    list_filter = [
        'verificacion_identidad_estado',
        'solicitud_enviada',
        'fee_promocion_activa',
        'calificacion_riesgo',
        'hogar_certificado_veterinaria'
    ]
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion', 'verificacion_completa']


@admin.register(SolicitudReserva)
class SolicitudReservaAdmin(admin.ModelAdmin):
    list_display = [
        'numero_reserva',
        'cliente',
        'superamigo',
        'servicio_tipo',
        'estado',
        'fecha_inicio',
        'fecha_fin',
        'precio_total',
        'fecha_creacion'
    ]
    list_filter = [
        'estado',
        'servicio_tipo',
        'fecha_inicio',
        'fecha_creacion'
    ]
    search_fields = [
        'numero_reserva',
        'cliente__email',
        'cliente__first_name',
        'cliente__last_name',
        'superamigo__email',
        'superamigo__first_name',
        'superamigo__last_name'
    ]
    readonly_fields = [
        'numero_reserva',
        'fecha_creacion',
        'fecha_actualizacion',
        'fecha_confirmacion_host',
        'fecha_confirmacion_cliente'
    ]
    ordering = ['-fecha_creacion']
    date_hierarchy = 'fecha_inicio'
    
    fieldsets = (
        ('Información de Reserva', {
            'fields': ('numero_reserva', 'estado', 'servicio_tipo')
        }),
        ('Participantes', {
            'fields': ('cliente', 'superamigo', 'telefono_cliente')
        }),
        ('Fechas', {
            'fields': (
                'fecha_inicio',
                'hora_inicio',
                'fecha_fin',
                'hora_fin',
                'fecha_creacion',
                'fecha_actualizacion',
                'fecha_confirmacion_host',
                'fecha_confirmacion_cliente'
            )
        }),
        ('Detalles del Servicio', {
            'fields': (
                'numero_mascotas',
                'detalles_mascotas',
                'upgrades_seleccionados'
            )
        }),
        ('Información Financiera', {
            'fields': (
                'precio_base',
                'precio_upgrades',
                'precio_total',
                'codigo_promocional',
                'descuento_aplicado',
                'precio_con_descuento',
                'tarifa_servicio',
                'transbank_transaction_id'
            )
        }),
        ('Mensajes', {
            'fields': ('mensaje_cliente', 'mensaje_respuesta')
        }),
        ('Control', {
            'fields': (
                'leida_por_superamigo',
                'confirmada_por_host',
                'confirmada_por_cliente'
            )
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('cliente', 'superamigo')
