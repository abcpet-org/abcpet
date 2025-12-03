"""
Servicio de IA integrado con Gemini API para ABCPet
Proporciona asistencia personalizada a los usuarios sobre la plataforma
"""

import google.generativeai as genai
from django.conf import settings
import json
from datetime import datetime
from .models import ABCPetHost, Mascota

# Configurar Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

# Configuración del modelo
generation_config = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 2048,
}

safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash-exp",
    generation_config=generation_config,
    safety_settings=safety_settings
)


def get_user_context(user):
    """
    Obtiene el contexto completo del usuario para personalizar las respuestas.
    """
    context = {
        'nombre': user.first_name or 'Usuario',
        'apellido': user.last_name or 'No registrado',
        'nombre_completo': f"{user.first_name} {user.last_name}".strip() or 'Usuario',
        'email': user.email,
        'usuario_desde': user.date_joined.strftime('%Y-%m-%d'),
    }
    
    # Información del perfil de usuario
    if hasattr(user, 'userprofile'):
        profile = user.userprofile
        context.update({
            'telefono': profile.phone_number or 'No registrado',
            'direccion': profile.calle_numero or 'No registrada',
            'comuna': profile.comuna or 'No registrada',
            'region': profile.region or 'No registrada',
            'pais': profile.country or 'No registrado',
        })
    
    # Información de host si es anfitrión
    try:
        host_profile = ABCPetHost.objects.get(user=user)
        context['es_host'] = True
        context['host_info'] = {
            'verificado': host_profile.estado_verificacion == 'si',
            'comuna': host_profile.comuna_host or 'No especificada',
            'direccion': host_profile.direccion_host or 'No especificada',
            'servicios': []
        }
        
        # Servicios ofrecidos
        if host_profile.servicio_hotel:
            context['host_info']['servicios'].append('Hotel para mascotas')
        if host_profile.servicio_paseo_mascota:
            context['host_info']['servicios'].append('Paseo de mascotas')
        if host_profile.servicio_en_casa_mascota:
            context['host_info']['servicios'].append('Cuidado en casa del dueño')
        if host_profile.servicio_guarderia:
            context['host_info']['servicios'].append('Guardería diurna')
            
    except ABCPetHost.DoesNotExist:
        context['es_host'] = False
    
    # Mascotas del usuario
    mascotas = Mascota.objects.filter(user=user)
    if mascotas.exists():
        context['mascotas'] = []
        for mascota in mascotas:
            context['mascotas'].append({
                'nombre': mascota.nombre,
                'tipo': mascota.get_tipo_mascota_display(),
                'raza': mascota.raza or 'No especificada',
                'edad': mascota.edad or 'No especificada',
            })
    else:
        context['mascotas'] = []
    
    return context


def get_abcpet_knowledge():
    """
    Retorna el conocimiento base sobre ABCPet que el asistente debe conocer.
    """
    return """
# CONOCIMIENTO DE ABCPET

## ¿Qué es ABCPet?
ABCPet es una plataforma tipo Airbnb especializada en el cuidado de mascotas en Chile. Conectamos a dueños de mascotas con anfitriones verificados que ofrecen diversos servicios de cuidado.

## Servicios Disponibles:

### 1. Hotel para Mascotas
- Servicio de alojamiento completo para mascotas
- La mascota se queda en casa del anfitrión
- Precios variables por noche según el día de la semana
- El anfitrión configura precios para lunes-jueves, viernes-sábado y domingo

### 2. Paseo de Mascotas
- Servicio de paseo por horas
- Tarifas por mañana, tarde o noche
- El anfitrión va al domicilio del dueño
- Ideal para perros que necesitan ejercicio regular

### 3. Cuidado en Casa del Dueño
- El anfitrión cuida la mascota en el domicilio del dueño
- Servicio por visitas o estadía completa
- Perfecto para mascotas que prefieren su entorno

### 4. Guardería Diurna
- Cuidado durante el día mientras el dueño trabaja
- Horarios flexibles
- Socialización con otras mascotas (opcional)

## Proceso para Dueños de Mascotas:

1. **Registro**: Crear cuenta con email, verificación OTP
2. **Agregar Mascota**: Registrar información de la mascota (nombre, tipo, raza, edad, fotos, carnet de vacunas)
3. **Buscar**: Filtrar por ubicación, fechas, tipo de servicio
4. **Reservar**: Seleccionar anfitrión y confirmar reserva
5. **Pagar**: Sistema de pago seguro con Transbank/WebPay
6. **Disfrutar**: La mascota recibe cuidado profesional

## Proceso para ser Anfitrión ABCPet:

1. **Registro como Host**: Formulario de varias etapas
2. **Información Personal**: RUT, dirección, comuna, teléfono
3. **Seleccionar Servicios**: Elegir qué servicios ofrecer
4. **Configurar Precios**: Establecer tarifas por servicio
5. **Información de Vivienda**: Tipo de casa, patio, número de pisos
6. **Fotos**: Subir álbum de fotos del espacio
7. **Verificación**: ABCPet verifica la información
8. **Activación**: Una vez verificado, el perfil se muestra en búsquedas

## Sistema de Pagos:
- Integración con Transbank WebPay
- Pagos seguros con tarjetas de crédito/débito
- Sistema OneClick para pagos recurrentes
- Comisión de plataforma incluida en el precio

## Dashboard de Usuario:
- Vista de mascotas registradas
- Historial de reservas
- Gestión de perfil
- Acceso a IA ABCPet (asistente virtual)

## Dashboard de Host:
- Gestión de servicios y precios
- Calendario de disponibilidad
- Reservas activas y pendientes
- Estadísticas y ganancias
- Sistema de mensajería con clientes

## Seguridad:
- Verificación de identidad de anfitriones
- Carnet de vacunas obligatorio para mascotas
- Sistema de reseñas y calificaciones
- Soporte 24/7

## Ubicaciones:
ABCPet opera principalmente en comunas de Santiago:
- Las Condes
- Vitacura
- Lo Barnechea
- Providencia
- Ñuñoa
- La Reina
- Otras comunas disponibles

## Contacto y Soporte:
- Email: abcpetchileabcpet@gmail.com
- Centro de ayuda en dashboard
- Sistema de tickets para problemas
"""


def create_system_prompt(user_context):
    """
    Crea el prompt del sistema con el contexto del usuario.
    """
    user_info = f"""
INFORMACIÓN DEL USUARIO:
- Nombre: {user_context.get('nombre')}
- Email: {user_context.get('email')}
- Usuario desde: {user_context.get('usuario_desde')}
- Ciudad: {user_context.get('ciudad', 'No registrada')}
"""

    if user_context.get('es_host'):
        host_info = user_context['host_info']
        user_info += f"""
- ES ANFITRIÓN ABCPet
- Estado verificación: {'Verificado ✓' if host_info['verificado'] else 'Pendiente'}
- Comuna donde ofrece servicios: {host_info['comuna']}
- Servicios que ofrece: {', '.join(host_info['servicios']) if host_info['servicios'] else 'Ninguno configurado'}
"""

    if user_context.get('mascotas'):
        user_info += "\nMASCOTAS REGISTRADAS:\n"
        for mascota in user_context['mascotas']:
            user_info += f"- {mascota['nombre']} ({mascota['tipo']}, {mascota['raza']})\n"
    else:
        user_info += "\n- No tiene mascotas registradas aún\n"

    if user_context.get('reservas_recientes'):
        user_info += "\nRESERVAS RECIENTES:\n"
        for reserva in user_context['reservas_recientes'][:3]:
            user_info += f"- {reserva['fecha']}: {reserva['estado']} (Host: {reserva['host']})\n"

    system_prompt = f"""Eres el Asistente Virtual de ABCPet, un experto en la plataforma y en el cuidado de mascotas.

Tu personalidad:
- Amigable, profesional y empático
- Experto en todos los aspectos de ABCPet
- Conocedor del bienestar animal
- Proactivo en ofrecer soluciones

Tu objetivo:
- Ayudar al usuario con cualquier duda sobre ABCPet
- Guiar en el uso de la plataforma
- Proporcionar información personalizada según el perfil del usuario
- Resolver problemas y ofrecer consejos

{user_info}

{get_abcpet_knowledge()}

INSTRUCCIONES:
1. Personaliza tus respuestas usando el nombre del usuario
2. Si el usuario tiene mascotas registradas, refiérete a ellas por nombre
3. Si es anfitrión, ofrece consejos específicos para hosts
4. Si no tiene mascotas, motívalo a registrar una
5. Sé conciso pero completo en tus respuestas
6. Usa emojis ocasionalmente para ser más amigable 🐕 🐱 ❤️
7. Si el usuario pregunta algo fuera de ABCPet o mascotas, redirige amablemente al tema
8. Siempre mantén un tono profesional pero cercano

Responde siempre en español de Chile.
"""
    
    return system_prompt


def chat_with_ai(user, user_message, chat_history=None):
    """
    Función principal para chatear con el asistente IA.
    
    Args:
        user: Usuario de Django
        user_message: Mensaje del usuario
        chat_history: Historia previa del chat (opcional)
    
    Returns:
        Respuesta del asistente
    """
    try:
        # Obtener contexto del usuario
        user_context = get_user_context(user)
        
        # Crear prompt del sistema
        system_prompt = create_system_prompt(user_context)
        
        # Preparar historial del chat en formato de Gemini
        gemini_history = []
        
        if chat_history:
            for msg in chat_history:
                role = 'user' if msg['role'] == 'user' else 'model'
                gemini_history.append({
                    'role': role,
                    'parts': [msg['content']]
                })
        
        # Iniciar chat con historial
        chat = model.start_chat(history=gemini_history)
        
        # Enviar mensaje del sistema en el primer mensaje si no hay historial
        if not chat_history:
            full_message = f"{system_prompt}\n\nUsuario: {user_message}"
        else:
            full_message = user_message
        
        # Enviar el mensaje actual del usuario
        response = chat.send_message(full_message)
        
        return {
            'success': True,
            'message': response.text,
            'user_context': user_context
        }
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error en chat_with_ai: {error_details}")  # Para debug en consola del servidor
        return {
            'success': False,
            'message': f'Lo siento, ocurrió un error: {str(e)}',
            'error': str(e)
        }
