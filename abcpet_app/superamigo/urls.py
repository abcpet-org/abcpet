"""
URLs para la app SuperAmigo
Panel de control para hosts aprobados
"""
from django.urls import path
from . import views

app_name = 'superamigo'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('servicios/', views.servicios_view, name='servicios'),
    path('reservas/', views.reservas_view, name='reservas'),
    path('mensajes/', views.mensajes_view, name='mensajes'),
    path('finanzas/', views.finanzas_view, name='finanzas'),
    path('configuracion/', views.configuracion_view, name='configuracion'),
    path('eliminar-foto/<int:foto_id>/', views.eliminar_foto_galeria, name='eliminar_foto_galeria'),
]
