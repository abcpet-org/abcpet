from django.contrib import admin

from .models import ArchivoMedia, PerfilPublicoExtra


@admin.register(PerfilPublicoExtra)
class PerfilPublicoExtraAdmin(admin.ModelAdmin):
    list_display = ('user', 'es_ejemplo', 'portada')
    list_filter = ('es_ejemplo',)
    search_fields = ('user__email', 'user__first_name', 'user__last_name')


@admin.register(ArchivoMedia)
class ArchivoMediaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'tipo', 'tamano', 'subido_por', 'actualizado')
    search_fields = ('nombre',)
    exclude = ('contenido',)
    readonly_fields = ('nombre', 'tipo', 'tamano', 'sha256', 'subido_por', 'creado', 'actualizado')
