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
        'verificacion_completa'
    ]
    list_filter = [
        'verificacion_identidad_estado',
        'solicitud_enviada',
        'fee_promocion_activa',
        'calificacion_riesgo'
    ]
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion', 'verificacion_completa']
