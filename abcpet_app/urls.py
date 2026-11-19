from django.urls import path, include, re_path
from django.shortcuts import redirect
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from django.contrib.auth import views as auth_views
from . import views
from . import admin_panel
from .ai_search import ai_search_view
from . import auth_views as auth_views_abc
from . import app_views as app_views_abc
from . import reserva_views
from . import administrador_views
from .views import (
    # Vistas de autenticación y perfil
    signup, login_view, logout_view, CustomLoginView,
    login_step1, login_step2, login_step3, login_step4, login_step5,
    resend_otp, resend_confirmation_email, confirm_email,
    email_confirmed, email_confirm_invalid,

    # Vistas de dashboard y perfil de usuario
    index, dashboard, dashboard_view, edit_profile, mi_perfil, update_profile,
    user_payment, user_wallet, save_profile_field, login_history,
    privacy_settings, billing_dashboard,

    # Vistas de mascotas
    detalle_mascota, crear_mascota, MascotaDetailView, obtener_razas,
    mascota_dashboard, mascota_dashboard_simple, editar_mascota, detalle_mascota_edit,

    # Vistas de anfitriones/proveedores
    register_host_view, register_host_success, host_account_dashboard, toggle_disponibilidad_reservas, approve_host_view, success_page, approve_individual_host_view,
    register_host1, register_host2, provider_profile, host_view,
    search_hosts, resultados_busqueda, detalle_host,

    # Vistas de administración
    admin_login, admin_dashboard, admin_logout, admin_dashboard_view,
    user_management_view, site_settings_view, edit_user_view, add_new_item,

    # Vistas de recuperación de contraseña
    send_reset_code, verify_code, change_password, password_changed,
    
    # Vistas de reservas y pagos
    iniciar_pago_reserva
)

# Importar vistas del wallet
from .wallet_views import (
    wallet_dashboard, purchase_credits, payment_return, 
    transaction_history, wallet_settings, apply_promo_code,
    transaction_detail, wallet_balance_api, refund_transaction, 
    transaction_status
)

# Configuración del router para API REST
router = DefaultRouter()
router.register(r'userprofile', views.UserProfileViewSet)

urlpatterns = [
    # Páginas principales
    path('', index, name='index'),
    path('api/ai-search/', ai_search_view, name='ai_search'),

    # Autenticación y registro
    path('signup/', auth_views_abc.signup_view, name='signup'),
    path('login/', auth_views_abc.login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    
    # Flujo de registro paso a paso
    # Registro en 2 pasos: /signup/ y verificación (las rutas antiguas redirigen)
    path('login/step1/', auth_views_abc.a_registro, name='login_step1'),
    path('login/step2/', auth_views_abc.a_registro, name='login_step2'),
    path('login/step3/', auth_views_abc.a_registro, name='login_step3'),
    path('login/step4/', auth_views_abc.a_registro, name='login_step4'),
    path('login/step5/', auth_views_abc.verificar_cuenta, name='login_step5'),
    path('resend-otp/', auth_views_abc.reenviar_codigo, name='resend_otp'),
    
    # Confirmación de correo electrónico
    path('resend_confirmation_email/', views.resend_confirmation_email, name='resend_confirmation_email'),
    path('email-confirmed/', views.email_confirmed, name='email_confirmed'),
    path('email-confirm-invalid/', views.email_confirm_invalid, name='email_confirm_invalid'),
    path('confirm-email/<str:token>/', views.confirm_email, name='confirm_email'),
    
    # Dashboard y perfil de usuario
    path('dashboard/', app_views_abc.dashboard, name='dashboard'),
    # Ruta de desarrollo para mostrar el modal de bienvenida (solo en DEBUG)
    path('dev/show_welcome/', views.dev_show_welcome, name='dev_show_welcome'),
    path('dashboard/billing/', billing_dashboard, name='billing'),
    path('edit_profile/', lambda request: redirect('mi_perfil', permanent=True), name='edit_profile'),
    path('mi_perfil/', app_views_abc.perfil, name='mi_perfil'),
    path('mi_perfil/guardar/', app_views_abc.perfil_guardar, name='perfil_guardar'),
    path('mi_perfil/foto/quitar/', app_views_abc.perfil_quitar_foto, name='perfil_quitar_foto'),
    path('dashboard/buscar/', app_views_abc.buscar_servicios, name='buscar_servicios'),
    path('update_profile/', update_profile, name='update_profile'),
    path('user_payment/', user_payment, name='user_payment'),
    path('user_wallet/', user_wallet, name='user_wallet'),
    path('save_profile_field/', save_profile_field, name='save_profile_field'),
    path('login_history/', login_history, name='login_history'),
    path('privacy_settings/', privacy_settings, name='privacy_settings'),
    
    # Gestión de mascotas
    # Mascotas (rediseño). Las rutas antiguas redirigen a las nuevas.
    path('dashboard/mascotas/', app_views_abc.mis_mascotas, name='mis_mascotas'),
    path('dashboard/mascotas/nueva/', app_views_abc.mascota_crear, name='mascota_crear'),
    path('dashboard/mascotas/<int:mascota_id>/', app_views_abc.mascota_detalle, name='mascota_detalle'),
    path('dashboard/mascotas/<int:mascota_id>/editar/', app_views_abc.mascota_editar, name='mascota_editar'),
    path('dashboard/mascotas/<int:mascota_id>/eliminar/', app_views_abc.mascota_eliminar, name='mascota_eliminar'),
    path('dashboard/mascotas/fotos/<int:foto_id>/eliminar/', app_views_abc.mascota_foto_eliminar, name='mascota_foto_eliminar'),
    path('crear_mascota/', app_views_abc.mascota_crear, name='crear_mascota'),
    path('detalle_mascota/<int:mascota_id>/', app_views_abc.legado_detalle, name='detalle_mascota'),
    path('detalle_mascota/', app_views_abc.legado_detalle, name='detalle_mascota'),
    path('editar_mascota/', app_views_abc.legado_editar, name='editar_mascota'),
    path('detalle_mascota_edit/', views.detalle_mascota_edit, name='detalle_mascota_edit'),
    path('obtener_razas/', obtener_razas, name='obtener_razas'),
    path('dashboard/mascota-dashboard/<int:mascota_id>/<path:nombre_mascota>/', app_views_abc.legado_detalle, name='mascota_dashboard'),
    # URL alternativa más simple solo con ID
    path('dashboard/mascota/<int:mascota_id>/', app_views_abc.legado_detalle, name='mascota_dashboard_simple'),
    
    # API y endpoints
    path('api/', include(router.urls)),
    path('api-token-auth/', obtain_auth_token, name='api_token_auth'),
    path('api/search-hosts/', views.search_hosts, name='search-hosts'),
    
    # Gestión de anfitriones/proveedores
    # El formulario legacy quedó fuera: todo el registro de cuidadores pasa por el flujo nuevo.
    path('register_host/', lambda r: redirect('host_registration:centro_progreso'), name='register_host'),
    path('register_host/success/', views.register_host_success, name='register_host_success'),
    path('host-account/', host_account_dashboard, name='host_account_dashboard'),
    path('host-account/toggle-disponibilidad/', views.toggle_disponibilidad_reservas, name='toggle_disponibilidad_reservas'),
    path('register_host1/', register_host1, name='register_host1'),
    path('register_host2/', views.register_host2, name='register_host2'),
    path('approve_host/', approve_host_view, name='approve_host'),
    path('approve_host/<int:host_id>/', approve_host_view, name='approve_host'),
    path('approve_host/approve/<int:host_id>/', approve_individual_host_view, name='approve_individual_host'),
    path('success/', success_page, name='success_page'),
    path('provider-profile/', views.provider_profile, name='provider_profile'),
    path('provider_profile', views.provider_profile, name='provider_profile'),
    path('host/', views.host_view, name='host'),
    path('host/<int:user_id>/', views.perfil_superamigo, name='perfil_superamigo'),
    path('host/<int:user_id>/solicitar/', reserva_views.solicitar_reserva, name='solicitar_reserva'),
    
    # Reservas
    path('dashboard/reservas/', app_views_abc.mis_reservas, name='reservas_usuario'),
    path('superamigo/reservas/', views.reservas_superamigo, name='reservas_superamigo'),
    path('superamigo/finanzas/', views.finanzas_superamigo, name='finanzas_superamigo'),
    path('reserva/<int:solicitud_id>/', reserva_views.detalle_reserva, name='detalle_reserva'),
    path('api/reserva/<int:solicitud_id>/mensajes/', reserva_views.reserva_mensajes, name='reserva_mensajes'),
    path('reserva/<int:solicitud_id>/rechazar/', views.rechazar_solicitud, name='rechazar_solicitud'),
    path('reserva/<int:solicitud_id>/confirmar-host/', views.confirmar_reserva_host, name='confirmar_reserva_host'),
    path('reserva/<int:solicitud_id>/confirmar-cliente/', views.confirmar_reserva_cliente, name='confirmar_reserva_cliente'),
    path('reserva/<int:solicitud_id>/pagar/', iniciar_pago_reserva, name='iniciar_pago_reserva'),
    path('reserva/<int:solicitud_id>/recibo-pdf/', views.descargar_recibo_pdf, name='descargar_recibo_pdf'),
    path('reserva/<int:solicitud_id>/liquidacion-pdf/', views.descargar_liquidacion_pdf, name='descargar_liquidacion_pdf'),
    
    # API de códigos promocionales
    path('api/validar-codigo-promo/', views.validar_codigo_promo, name='validar_codigo_promo'),
    
    # APIs de cotizaciones y mensajes
    path('aprobar-cotizacion/<int:cotizacion_id>/', views.aprobar_cotizacion, name='aprobar_cotizacion'),
    path('rechazar-cotizacion/<int:cotizacion_id>/', views.rechazar_cotizacion, name='rechazar_cotizacion'),
    path('crear-cotizacion/<int:solicitud_id>/', views.crear_cotizacion, name='crear_cotizacion'),
    path('pagar-cotizacion/<int:cotizacion_id>/', views.pagar_cotizacion, name='pagar_cotizacion'),
    path('api/mensajes/<int:solicitud_id>/ultimos/', views.api_mensajes_ultimos, name='api_mensajes_ultimos'),
    path('api/mensajes/<int:solicitud_id>/typing/', views.api_typing, name='api_typing'),
    
    # Super Admin Dashboard
    path('superadmin/', views.superadmin_dashboard, name='superadmin_dashboard'),
    path('superadmin/overview/', views.superadmin_overview, name='superadmin_overview'),
    path('superadmin/analytics/', views.superadmin_analytics, name='superadmin_analytics'),
    path('superadmin/hosts/', views.superadmin_hosts, name='superadmin_hosts'),
    path('superadmin/hosts/<int:user_id>/detalle/', views.superadmin_host_detalle, name='superadmin_host_detalle'),
    path('superadmin/hosts/<int:user_id>/actualizar/', views.superadmin_host_actualizar, name='superadmin_host_actualizar'),
    path('superadmin/reservations/', views.superadmin_reservations, name='superadmin_reservations'),
    path('superadmin/users/', views.superadmin_users, name='superadmin_users'),
    path('superadmin/users/<int:user_id>/detalle/', views.superadmin_user_detalle, name='superadmin_user_detalle'),
    path('superadmin/users/<int:user_id>/actualizar/', views.superadmin_user_actualizar, name='superadmin_user_actualizar'),
    path('superadmin/payments/', views.superadmin_payments, name='superadmin_payments'),
    path('superadmin/settings/', views.superadmin_settings, name='superadmin_settings'),
    path('superadmin/actualizar-estado-pago/', views.actualizar_estado_pago, name='actualizar_estado_pago'),
    path('superadmin/subir-comprobante/', views.subir_comprobante_pago, name='subir_comprobante_pago'),
    path('superadmin/detalle-cotizacion/<int:cotizacion_id>/', views.detalle_cotizacion_pago, name='detalle_cotizacion_pago'),
    
    path('resultados_busqueda', views.resultados_busqueda, name='resultados_busqueda'),
    re_path(r'^resultados_busqueda/$', views.resultados_busqueda, name='resultados_busqueda'),
    path('detalle_host/<int:anfitrion_id>/', views.detalle_host, name='detalle_host'),
    path('perfil_host/<int:host_id>/', views.perfil_publico_host, name='perfil_publico_host'),
    
    # Gestión de contraseñas
    path('change_password/', change_password, name='change_password'),
    path('change_password/<int:user_id>/', change_password, name='change_password'),
    path('send_reset_code/', send_reset_code, name='send_reset_code'),
    path('verify_code/', verify_code, name='verify_code'),
    path('password_changed/', password_changed, name='password_changed'),
    
    # Rutas de restablecimiento de contraseña de Django
    path('reset_password/', auth_views.PasswordResetView.as_view(template_name="reset_password.html"), name="reset_password"),
    path('reset_password_sent/', auth_views.PasswordResetDoneView.as_view(template_name="reset_password_sent.html"), name="password_reset_done"),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name="reset_password_confirm.html"), name="password_reset_confirm"),
    path('reset_password_complete/', auth_views.PasswordResetCompleteView.as_view(template_name="reset_password_complete.html"), name="password_reset_complete"),
    
    # Sistema de Soporte
    path('soporte/', views.soporte_centro, name='soporte_centro'),
    path('soporte/mis-tickets/', views.mis_tickets, name='mis_tickets'),
    path('soporte/configuracion/', views.configuracion_soporte, name='configuracion_soporte'),
    path('soporte/crear-ticket/', views.crear_ticket, name='crear_ticket'),
    path('soporte/ticket/<str:ticket_id>/', views.detalle_ticket, name='detalle_ticket'),
    
    # Administración
    path('administrador/login/', admin_login, name='admin_login'),
    path('administrador/logout/', admin_logout, name='admin_logout'),

    # Panel de administración moderno (gestiona todos los modelos en tiempo real)
    path('administrador/', administrador_views.inicio, name='panel_home'),
    path('administrador/dashboard/', administrador_views.inicio, name='admin_dashboard'),
    path('administrador/ingresos/', administrador_views.ingresos, name='adm_ingresos'),
    path('administrador/reservas/', administrador_views.reservas, name='adm_reservas'),
    path('administrador/reservas/lote/', administrador_views.reservas_lote, name='adm_reservas_lote'),
    path('administrador/calendario/', administrador_views.calendario, name='adm_calendario'),
    path('administrador/pendientes/', administrador_views.pendientes_json, name='adm_pendientes'),
    path('administrador/superamigos/', administrador_views.superamigos, name='adm_superamigos'),
    path('administrador/superamigos/<int:user_id>/estado/', administrador_views.superamigo_estado, name='adm_superamigo_estado'),
    path('administrador/tickets/', administrador_views.tickets, name='adm_tickets'),
    path('administrador/tickets/<str:ticket_id>/', administrador_views.ticket_detalle, name='adm_ticket'),
    path('administrador/tickets/<str:ticket_id>/asignar/', administrador_views.ticket_asignar, name='adm_ticket_asignar'),
    path('administrador/buscar/', administrador_views.buscar, name='adm_buscar'),
    path('administrador/usuarios/', administrador_views.usuarios, name='adm_usuarios'),
    path('administrador/usuarios/<int:user_id>/', administrador_views.usuario_detalle, name='adm_usuario'),
    path('administrador/usuarios/<int:user_id>/activo/', administrador_views.usuario_activo, name='adm_usuario_activo'),
    path('administrador/modelos/', admin_panel.panel_index, name='panel_index'),
    path('administrador/m/<str:app_label>/<str:model_name>/', admin_panel.panel_list, name='panel_list'),
    path('administrador/m/<str:app_label>/<str:model_name>/nuevo/', admin_panel.panel_create, name='panel_create'),
    path('administrador/m/<str:app_label>/<str:model_name>/<str:pk>/editar/', admin_panel.panel_edit, name='panel_edit'),
    path('administrador/m/<str:app_label>/<str:model_name>/<str:pk>/eliminar/', admin_panel.panel_delete, name='panel_delete'),
    path('user-management/', views.user_management_view, name='user_management'),
    path('site-settings/', views.site_settings_view, name='site_settings'),
    path('edit-user/<int:user_id>/', views.edit_user_view, name='edit_user'),
    path('add_new_item/', views.add_new_item, name='add_new_item'),
    
    
    path('update-user/', views.update_user, name='update_user'),
    path('update-user-info/', views.update_user_info, name='update_user_info'),
    path('update-profile-picture/', views.update_profile_picture, name='update_profile_picture'),
    path('upload-identity-document/', views.upload_identity_document, name='upload_identity_document'),

    # Sistema de Monedero Profesional (URLs directas para compatibilidad)
    path('wallet/', wallet_dashboard, name='wallet_dashboard'),
    path('wallet/purchase/', purchase_credits, name='purchase_credits'),
    path('wallet/payment-return/', payment_return, name='payment_return'),
    path('wallet/history/', transaction_history, name='transaction_history'),
    path('wallet/transaction/<str:transaction_id>/', transaction_detail, name='transaction_detail'),
    path('wallet/transaction/<str:transaction_id>/refund/', refund_transaction, name='refund_transaction'),
    path('wallet/transaction/<str:transaction_id>/status/', transaction_status, name='transaction_status'),
    path('wallet/settings/', wallet_settings, name='wallet_settings'),
    path('wallet/promo/', apply_promo_code, name='apply_promo_code'),
    
    # API endpoints del wallet
    path('wallet/api/balance/', wallet_balance_api, name='wallet_balance_api'),

    # Sistema de Soporte - URLs completas
    path('soporte/', views.soporte_centro, name='soporte_centro'),
    path('soporte/crear-ticket/', views.crear_ticket, name='crear_ticket'),
    path('soporte/mis-tickets/', views.mis_tickets, name='mis_tickets'),
    path('soporte/ticket/<str:ticket_id>/', views.detalle_ticket, name='detalle_ticket'),
    path('soporte/ticket/<str:ticket_id>/cerrar/', views.cerrar_ticket, name='cerrar_ticket'),
    path('soporte/configuracion/', views.configuracion_soporte, name='configuracion_soporte'),
    path('soporte/calificar/<str:ticket_id>/', views.calificar_ticket, name='calificar_ticket'),
    path('soporte/cerrar/<str:ticket_id>/', views.cerrar_ticket, name='cerrar_ticket'),

    # Asistente IA ABCPet
    path('ai/chat/', views.ai_chat, name='ai_chat'),
    
    # Host Registration Module
    path('host_registration/', include('abcpet_app.host_registration.urls')),
    
    # Páginas informativas - Servicios
    path('servicios/hospedaje/', views.servicio_hospedaje, name='servicio_hospedaje'),
    path('servicios/paseo-perros/', views.servicio_paseo, name='servicio_paseo'),
    path('servicios/cuidado-domicilio/', views.servicio_domicilio, name='servicio_domicilio'),
    path('servicios/guarderia-entrenamiento/', views.servicio_guarderia, name='servicio_guarderia'),
    path('servicios/consultas-veterinarias/', views.servicio_veterinaria, name='servicio_veterinaria'),
    
    # Páginas informativas - ABCPet
    path('sobre-nosotros/', views.sobre_nosotros, name='sobre_nosotros'),
    path('como-funciona/', views.como_funciona, name='como_funciona'),
    path('testimonios/', views.testimonios, name='testimonios'),
    path('blog/', views.blog, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('app-movil/', views.app_movil, name='app_movil'),
    
    # Páginas informativas - Soporte
    path('centro-ayuda/', views.centro_ayuda, name='centro_ayuda'),
    path('preguntas-frecuentes/', views.faq, name='faq'),
    path('contacto/', views.contacto, name='contacto'),
    path('garantia/', views.garantia, name='garantia'),
    
    # Alias y redirecciones
    path('url1/', views.dashboard, name='url1'),
]