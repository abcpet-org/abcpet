from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.safestring import mark_safe

from .models import (
    UserProfile, CedulaChilena, AntecedentesPenales,
    UserPayment, UserWallet, Transaccion,
    Mascota, MascotaFoto,
    Testimonio, BlogPost, AppMovilDownload, PreguntaFrecuente,
    PromoCode, PromoCodeUsage
)

# Importar configuración del sistema de soporte
from .admin_soporte import *
from django.utils.html import mark_safe
admin.site.register(MascotaFoto) 
from .models import ABCPetHost
from .models import LoginDetail
from .models import CustomUser
from .models import OTPCode
from .forms import CedulaChilenaAdminForm



admin.site.register(LoginDetail)


@admin.register(OTPCode)
class OTPCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'created_at', 'expires_at', 'is_used')
    list_filter = ('is_used', 'created_at')
    search_fields = ('user__email', 'code')

# Define una clase para personalizar la visualización del UserProfile en el admin.
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'calle_numero', 'info_adicional', 'comuna', 'region', 'postal_code', 'country', 'phone_number', 'rut', 'fecha_nacimiento', 'genero', 'newsletter_email', 'newsletter_telefono')


# Registra el UserProfileAdmin con el modelo UserProfile.
admin.site.register(UserProfile, UserProfileAdmin)

# Utiliza UserAdmin para personalizar la visualización del modelo de usuario en el admin.
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')


# Define una clase para personalizar la visualización del UserPayment en el admin.
class UserPaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'card_number', 'cvc', 'expiration_date', 'card_type')
    

class TransaccionInline(admin.TabularInline):
    model = Transaccion

class UserWalletAdmin(admin.ModelAdmin):
    inlines = [TransaccionInline]
    list_display = ['user', 'balance', 'promo_used']
    readonly_fields = ['user', 'balance', 'promo_used']
    



# Desregistra el modelo User predeterminado y vuelve a registrar con CustomUserAdmin.

admin.site.register(User, CustomUserAdmin)
admin.site.register(UserPayment)
admin.site.register(UserWallet, UserWalletAdmin)






@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'tipo_mascota',
        'nombre_mascota',
        'peso',
        'edad',
        'sexo',
        'raza',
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
    )
    
    search_fields = ['nombre_mascota', 'user__username']

    def ver_imagen(self, obj):
        return '<img src="%s" width="50" height="50" />' % obj.imagen.url if obj.imagen else ''

    ver_imagen.short_description = 'Galería de Fotos'
    
    
    
    
@admin.register(ABCPetHost)
class ABCPetHostAdmin(admin.ModelAdmin):
    list_display = ['user', 'aprobado']
    actions = ['approve_host', 'reject_host']

    def approve_host(self, request, queryset):
        queryset.update(aprobado=True)
    approve_host.short_description = "Aprobar seleccionados como anfitriones"

    def reject_host(self, request, queryset):
        queryset.update(aprobado=False)
    reject_host.short_description = "Rechazar seleccionados como anfitriones"
    
    

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('email', 'username', 'first_name', 'last_name', 'is_staff')
    list_filter = ('email', 'username', 'is_staff', 'is_superuser')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {
            'fields': ('is_staff', 'is_active', 'is_superuser',
                       'groups', 'user_permissions')
        }),

    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
    )
    search_fields = ('email', 'username')
    ordering = ('email',)
    
admin.site.register(CustomUser, CustomUserAdmin)


@admin.register(CedulaChilena)
class CedulaChilenaAdmin(admin.ModelAdmin):
    """
    Configuración del admin para gestionar cédulas chilenas
    """
    form = CedulaChilenaAdminForm
    
    list_display = [
        'user', 'nombres', 'apellidos', 'rut', 'sexo', 
        'estado_documento', 'estado_verificacion', 'dias_para_vencimiento',
        'fecha_vencimiento', 'formato_cedula', 'fecha_subida'
    ]
    
    list_filter = [
        'estado_documento', 'estado_verificacion', 'formato_cedula',
        'sexo', 'nacionalidad', 'fecha_subida'
    ]
    
    search_fields = [
        'user__email', 'user__username', 'nombres', 'apellidos', 
        'rut', 'user__first_name', 'user__last_name'
    ]
    
    readonly_fields = [
        'fecha_subida', 'fecha_actualizacion', 'dias_para_vencimiento',
        'texto_ocr_extraido', 'confianza_ocr', 'preview_imagen'
    ]
    
    fieldsets = (
        ('Usuario Asociado', {
            'fields': ('user',)
        }),
        ('Información Personal', {
            'fields': ('nombres', 'apellidos', 'rut', 'sexo', 'nacionalidad')
        }),
        ('Fechas del Documento', {
            'fields': ('fecha_nacimiento', 'fecha_emision', 'fecha_vencimiento', 'dias_para_vencimiento')
        }),
        ('Documento', {
            'fields': ('formato_cedula', 'imagen_documento', 'preview_imagen')
        }),
        ('Estados', {
            'fields': ('estado_documento', 'estado_verificacion', 'motivo_rechazo')
        }),
        ('OCR y Validación', {
            'fields': ('texto_ocr_extraido', 'confianza_ocr'),
            'classes': ('collapse',)
        }),
        ('Metadatos', {
            'fields': ('fecha_subida', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['aprobar_verificacion', 'rechazar_verificacion', 'actualizar_estado_documento']
    
    def preview_imagen(self, obj):
        """
        Muestra una vista previa de la imagen en el admin
        """
        if obj.imagen_documento:
            return mark_safe(f'<img src="{obj.imagen_documento.url}" style="max-width: 300px; max-height: 200px;" />')
        return "Sin imagen"
    preview_imagen.short_description = "Vista Previa"
    
    def aprobar_verificacion(self, request, queryset):
        """
        Acción para aprobar verificaciones masivamente
        """
        updated = queryset.update(estado_verificacion='aprobado', motivo_rechazo='')
        self.message_user(request, f'{updated} cédulas fueron aprobadas.')
    aprobar_verificacion.short_description = "Aprobar verificación seleccionadas"
    
    def rechazar_verificacion(self, request, queryset):
        """
        Acción para rechazar verificaciones masivamente
        """
        updated = queryset.update(estado_verificacion='rechazado')
        self.message_user(request, f'{updated} cédulas fueron rechazadas.')
    rechazar_verificacion.short_description = "Rechazar verificación seleccionadas"
    
    def actualizar_estado_documento(self, request, queryset):
        """
        Actualiza el estado del documento basado en la fecha de vencimiento
        """
        updated = 0
        for cedula in queryset:
            cedula.save()  # Esto ejecuta la lógica del método save() que actualiza el estado
            updated += 1
        self.message_user(request, f'Estado actualizado para {updated} cédulas.')
    actualizar_estado_documento.short_description = "Actualizar estado de documento"


@admin.register(AntecedentesPenales)
class AntecedentesPenalesAdmin(admin.ModelAdmin):
    """
    Configuración del admin para gestionar antecedentes penales
    """
    list_display = [
        'user', 'folio', 'codigo_verificacion', 'fecha_emision', 
        'estado_verificacion', 'dias_desde_emision', 'es_apto', 'fecha_subida'
    ]
    
    list_filter = [
        'estado_verificacion', 'registro_condenas', 'registro_violencia_intrafamiliar',
        'fecha_emision', 'fecha_subida'
    ]
    
    search_fields = [
        'user__email', 'user__username', 'folio', 'codigo_verificacion',
        'user__first_name', 'user__last_name', 'nombres', 'apellidos'
    ]
    
    readonly_fields = [
        'fecha_subida', 'dias_desde_emision', 'es_apto', 'esta_vigente',
        'nombre_completo', 'preview_documento'
    ]
    
    fieldsets = (
        ('Usuario Asociado', {
            'fields': ('user',)
        }),
        ('Información del Certificado', {
            'fields': ('folio', 'codigo_verificacion', 'fecha_emision', 'dias_desde_emision', 'esta_vigente')
        }),
        ('Información Personal', {
            'fields': ('nombres', 'apellidos', 'nombre_completo', 'rut_certificado', 'fecha_nacimiento')
        }),
        ('Resultados del Certificado', {
            'fields': ('registro_condenas', 'registro_violencia_intrafamiliar', 'es_apto')
        }),
        ('Documento', {
            'fields': ('documento_pdf', 'preview_documento')
        }),
        ('Verificación', {
            'fields': ('estado_verificacion', 'fecha_verificacion', 'verificado_por', 'observaciones')
        }),
        ('Metadatos', {
            'fields': ('fecha_subida',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['aprobar_verificacion', 'rechazar_verificacion', 'marcar_como_pendiente']
    
    def preview_documento(self, obj):
        """
        Muestra un enlace para descargar el documento PDF
        """
        if obj.documento_pdf:
            return mark_safe(f'<a href="{obj.documento_pdf.url}" target="_blank">📄 Ver Documento PDF</a>')
        return "Sin documento"
    preview_documento.short_description = "Documento"
    
    def aprobar_verificacion(self, request, queryset):
        """
        Acción para aprobar verificaciones masivamente
        """
        updated = queryset.update(estado_verificacion='aprobado', observaciones='')
        self.message_user(request, f'{updated} certificados fueron aprobados.')
    aprobar_verificacion.short_description = "Aprobar verificación seleccionadas"
    
    def rechazar_verificacion(self, request, queryset):
        """
        Acción para rechazar verificaciones masivamente
        """
        updated = queryset.update(estado_verificacion='rechazado')
        self.message_user(request, f'{updated} certificados fueron rechazados.')
    rechazar_verificacion.short_description = "Rechazar verificación seleccionadas"
    
    def marcar_como_pendiente(self, request, queryset):
        """
        Marca certificados como pendientes de revisión
        """
        updated = queryset.update(estado_verificacion='pendiente', observaciones='')
        self.message_user(request, f'{updated} certificados marcados como pendientes.')
    marcar_como_pendiente.short_description = "Marcar como pendiente"


# ============================================
# ADMIN - PÁGINAS DINÁMICAS
# ============================================

@admin.register(Testimonio)
class TestimonioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'servicio', 'calificacion', 'destacado', 'activo', 'fecha')
    list_filter = ('servicio', 'calificacion', 'destacado', 'activo', 'fecha')
    search_fields = ('nombre', 'comentario', 'servicio', 'ubicacion')
    list_editable = ('destacado', 'activo')
    date_hierarchy = 'fecha'
    ordering = ('-fecha', '-destacado')
    
    fieldsets = (
        ('Información del Cliente', {
            'fields': ('user', 'nombre', 'avatar', 'ubicacion')
        }),
        ('Testimonio', {
            'fields': ('servicio', 'calificacion', 'comentario')
        }),
        ('Información de la Mascota', {
            'fields': ('mascota_nombre', 'mascota_tipo')
        }),
        ('Estado', {
            'fields': ('destacado', 'activo', 'fecha')
        }),
    )


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'autor', 'publicado', 'destacado', 'vistas', 'fecha_publicacion')
    list_filter = ('categoria', 'publicado', 'destacado', 'fecha_publicacion')
    search_fields = ('titulo', 'resumen', 'contenido', 'tags')
    list_editable = ('publicado', 'destacado')
    prepopulated_fields = {'slug': ('titulo',)}
    date_hierarchy = 'fecha_publicacion'
    ordering = ('-fecha_publicacion', '-destacado')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('titulo', 'slug', 'autor', 'categoria')
        }),
        ('Contenido', {
            'fields': ('resumen', 'contenido', 'imagen_portada', 'tags')
        }),
        ('Estado y Estadísticas', {
            'fields': ('publicado', 'destacado', 'vistas', 'fecha_publicacion')
        }),
    )


@admin.register(AppMovilDownload)
class AppMovilDownloadAdmin(admin.ModelAdmin):
    list_display = ('user', 'plataforma', 'version', 'fecha_descarga')
    list_filter = ('plataforma', 'version', 'fecha_descarga')
    search_fields = ('user__email', 'user__username')
    date_hierarchy = 'fecha_descarga'
    ordering = ('-fecha_descarga',)


@admin.register(PreguntaFrecuente)
class PreguntaFrecuenteAdmin(admin.ModelAdmin):
    list_display = ('pregunta', 'categoria', 'orden', 'activo', 'vistas')
    list_filter = ('categoria', 'activo')
    search_fields = ('pregunta', 'respuesta')
    list_editable = ('orden', 'activo')
    ordering = ('categoria', 'orden')
    
    fieldsets = (
        ('Información', {
            'fields': ('categoria', 'pregunta', 'respuesta')
        }),
        ('Estado', {
            'fields': ('orden', 'activo', 'vistas')
        }),
    )


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = [
        'code',
        'discount_type',
        'discount_value',
        'usage_count',
        'usage_limit',
        'valid_from',
        'valid_until',
        'is_active',
        'display_status'
    ]
    list_filter = [
        'discount_type',
        'is_active',
        'valid_from',
        'valid_until'
    ]
    search_fields = [
        'code',
        'description'
    ]
    readonly_fields = [
        'usage_count',
        'created_at',
        'updated_at'
    ]
    ordering = ['-created_at']
    date_hierarchy = 'valid_from'
    
    fieldsets = (
        ('Información del Código', {
            'fields': ('code', 'description')
        }),
        ('Configuración de Descuento', {
            'fields': (
                'discount_type',
                'discount_value',
                'min_purchase_amount',
                'max_discount_amount'
            )
        }),
        ('Límites de Uso', {
            'fields': (
                'usage_limit',
                'usage_count'
            )
        }),
        ('Validez', {
            'fields': (
                'valid_from',
                'valid_until',
                'is_active'
            )
        }),
        ('Metadatos', {
            'fields': (
                'created_at',
                'updated_at'
            ),
            'classes': ('collapse',)
        }),
    )
    
    def display_status(self, obj):
        """Muestra el estado del código promocional"""
        if obj.is_valid():
            return mark_safe('<span style="color: green; font-weight: bold;">✓ Válido</span>')
        elif not obj.is_active:
            return mark_safe('<span style="color: red;">✗ Inactivo</span>')
        elif obj.usage_limit and obj.usage_count >= obj.usage_limit:
            return mark_safe('<span style="color: orange;">⚠ Límite alcanzado</span>')
        else:
            return mark_safe('<span style="color: gray;">⏱ Expirado</span>')
    
    display_status.short_description = 'Estado'
    
    actions = ['activate_codes', 'deactivate_codes']
    
    def activate_codes(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} código(s) activado(s) exitosamente.')
    activate_codes.short_description = 'Activar códigos seleccionados'
    
    def deactivate_codes(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} código(s) desactivado(s) exitosamente.')
    deactivate_codes.short_description = 'Desactivar códigos seleccionados'


@admin.register(PromoCodeUsage)
class PromoCodeUsageAdmin(admin.ModelAdmin):
    list_display = [
        'user',
        'promo_code',
        'discount_applied',
        'used_at'
    ]
    list_filter = [
        'used_at',
        'promo_code'
    ]
    search_fields = [
        'user__email',
        'user__username',
        'promo_code__code'
    ]
    readonly_fields = [
        'user',
        'promo_code',
        'discount_applied',
        'used_at'
    ]
    ordering = ['-used_at']
    date_hierarchy = 'used_at'
    
    def has_add_permission(self, request):
        """No permitir crear usos manualmente"""
        return False

