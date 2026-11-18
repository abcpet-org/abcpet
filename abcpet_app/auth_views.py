"""
Ingreso, registro y verificación de cuenta.

Registro en 2 pasos: (1) nombre, correo y contraseña → la cuenta se crea inactiva y se envía un
código de 6 dígitos; (2) el código activa la cuenta e inicia sesión. La contraseña nunca pasa por
la sesión. Quien abandonó la verificación puede retomarla iniciando sesión.
"""
import threading
import time
from collections import deque

from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

User = get_user_model()

# ---------------------------------------------------------------- límites por IP (en memoria del proceso)
_lock = threading.Lock()
_eventos = {}


def _excede(clave, maximo, ventana_s):
    ahora = time.time()
    with _lock:
        q = _eventos.setdefault(clave, deque())
        while q and ahora - q[0] > ventana_s:
            q.popleft()
        return len(q) >= maximo


def _registrar(clave):
    with _lock:
        _eventos.setdefault(clave, deque()).append(time.time())
        if len(_eventos) > 20000:
            _eventos.clear()


def _limpiar(clave):
    with _lock:
        _eventos.pop(clave, None)


def _ip(request):
    fwd = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return (fwd.split(',')[0].strip() if fwd else request.META.get('REMOTE_ADDR', '')) or 'anon'


def _destino_seguro(request, url, por_defecto='dashboard'):
    if url and url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return url
    return reverse(por_defecto)


def _enmascarar(email):
    usuario, _, dominio = (email or '').partition('@')
    if not dominio:
        return email
    visible = usuario[:2] if len(usuario) > 3 else usuario[:1]
    return f'{visible}{"•" * min(max(len(usuario) - len(visible), 2), 6)}@{dominio}'


def _enviar_codigo(request, user):
    from abcpet_app.utils.email_utils import send_otp_email
    send_otp_email(user)
    request.session['signup_user_id'] = user.id
    request.session['codigo_enviado_en'] = time.time()
    request.session.pop('codigo_intentos', None)


def _preparar_cuenta(user):
    """Perfil y monedero que el resto del sitio espera encontrar."""
    from abcpet_app.models import UserProfile, UserWallet
    UserProfile.objects.get_or_create(user=user)
    if not UserWallet.objects.filter(user=user).exists():
        UserWallet.objects.create(user=user, balance=0)


# ---------------------------------------------------------------- ingreso
@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect(_destino_seguro(request, request.GET.get('next')))

    contexto = {
        'next': request.POST.get('next') or request.GET.get('next', ''),
        'email': request.session.pop('prefill_email', '') or request.GET.get('email', ''),
    }
    if request.method != 'POST':
        return render(request, 'abcpet_app/auth/login.html', contexto)

    email = (request.POST.get('email') or '').strip()
    password = request.POST.get('password') or ''
    contexto['email'] = email
    clave = f'login:{_ip(request)}:{email.lower()}'

    if not email or not password:
        contexto['error'] = 'Ingresa tu correo y tu contraseña.'
        return render(request, 'abcpet_app/auth/login.html', contexto, status=400)
    if _excede(clave, 8, 15 * 60):
        contexto['error'] = 'Demasiados intentos. Espera unos minutos o recupera tu contraseña.'
        return render(request, 'abcpet_app/auth/login.html', contexto, status=429)

    user = authenticate(request, username=email, password=password)
    if user is not None:
        _limpiar(clave)
        login(request, user)
        request.session.set_expiry(1209600 if request.POST.get('remember_me') else 0)
        return redirect(_destino_seguro(request, contexto['next']))

    # ¿Cuenta creada pero sin verificar? Se retoma la verificación en vez de dejarla atrapada.
    pendiente = User.objects.filter(email__iexact=email, is_active=False).order_by('-date_joined').first()
    if pendiente and pendiente.check_password(password):
        _limpiar(clave)
        _enviar_codigo(request, pendiente)
        request.session['signup_next'] = contexto['next']
        messages.info(request, 'Tu cuenta aún no está verificada. Te enviamos un código nuevo a tu correo.')
        return redirect('login_step5')

    _registrar(clave)
    contexto['error'] = 'Correo o contraseña incorrectos.'
    return render(request, 'abcpet_app/auth/login.html', contexto, status=401)


# ---------------------------------------------------------------- registro
@never_cache
def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    datos = {k: (request.POST.get(k) or '').strip() for k in ('first_name', 'last_name', 'email')} \
        if request.method == 'POST' else {'email': request.GET.get('email', '')}
    contexto = {'datos': datos, 'errores': {}, 'next': request.POST.get('next') or request.GET.get('next', '')}
    if request.method != 'POST':
        return render(request, 'abcpet_app/auth/signup.html', contexto)

    errores = contexto['errores']
    password = request.POST.get('password') or ''
    if not datos['first_name']:
        errores['first_name'] = 'Cuéntanos tu nombre.'
    if not datos['last_name']:
        errores['last_name'] = 'Cuéntanos tu apellido.'
    try:
        validate_email(datos['email'])
    except ValidationError:
        errores['email'] = 'Revisa tu correo, parece incompleto.'
    if not request.POST.get('acepta_terminos'):
        errores['terminos'] = 'Debes aceptar los términos para continuar.'
    if 'email' not in errores and User.objects.filter(email__iexact=datos['email'], is_active=True).exists():
        errores['email'] = 'Ya existe una cuenta con este correo.'
        contexto['cuenta_existe'] = True
    if not errores.get('password'):
        candidato = User(first_name=datos['first_name'], last_name=datos['last_name'],
                         email=datos['email'], username=datos['email'])
        with translation.override('es'):
            try:
                validate_password(password, user=candidato)
            except ValidationError as e:
                errores['password'] = ' '.join(e.messages)
    if errores:
        return render(request, 'abcpet_app/auth/signup.html', contexto, status=400)

    clave_ip = f'signup:{_ip(request)}'
    if _excede(clave_ip, 6, 60 * 60):
        contexto['error'] = 'Demasiados registros desde esta conexión. Intenta más tarde.'
        return render(request, 'abcpet_app/auth/signup.html', contexto, status=429)
    _registrar(clave_ip)

    email = datos['email'].lower()
    User.objects.filter(email__iexact=email, is_active=False).delete()  # registros abandonados
    user = User.objects.create_user(username=email, email=email, password=password,
                                    first_name=datos['first_name'][:60], last_name=datos['last_name'][:60],
                                    is_active=False)
    _enviar_codigo(request, user)
    request.session['signup_next'] = contexto['next']
    return redirect('login_step5')


@never_cache
def verificar_cuenta(request):
    from abcpet_app.models import OTPCode
    uid = request.session.get('signup_user_id') or request.session.get('user_id')
    user = User.objects.filter(id=uid).first() if uid else None
    if user is None:
        messages.info(request, 'Empecemos: crea tu cuenta en un minuto.')
        return redirect('signup')
    if user.is_active:
        return redirect('login')

    otp = OTPCode.objects.filter(user=user, is_used=False, expires_at__gt=timezone.now()).order_by('-created_at').first()
    contexto = {
        'email': _enmascarar(user.email),
        'nombre': user.first_name,
        'expira_en': int((otp.expires_at - timezone.now()).total_seconds()) if otp else 0,
        'reenviar_en': max(0, int(60 - (time.time() - request.session.get('codigo_enviado_en', 0)))),
    }
    if request.method != 'POST':
        return render(request, 'abcpet_app/auth/verificar.html', contexto)

    codigo = ''.join(ch for ch in (request.POST.get('codigo') or request.POST.get('otp_code') or '') if ch.isdigit())
    if otp and codigo and codigo == otp.code:
        otp.is_used = True
        otp.save(update_fields=['is_used'])
        user.is_active = True
        if hasattr(user, 'is_confirmed'):
            user.is_confirmed = True
        user.save()
        _preparar_cuenta(user)
        try:
            from abcpet_app.utils.email_utils import send_welcome_email
            send_welcome_email(user)
        except Exception:
            pass
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        destino = _destino_seguro(request, request.session.pop('signup_next', ''))
        for k in ('signup_user_id', 'user_id', 'codigo_enviado_en', 'codigo_intentos', 'user_email', 'user_password'):
            request.session.pop(k, None)
        request.session['show_welcome_modal'] = True
        return redirect(destino)

    intentos = request.session.get('codigo_intentos', 0) + 1
    request.session['codigo_intentos'] = intentos
    if intentos >= 5:
        OTPCode.objects.filter(user=user, is_used=False).update(is_used=True)
        request.session['codigo_intentos'] = 0
        contexto['expira_en'] = 0
        contexto['error'] = 'Demasiados intentos. Pide un código nuevo.'
    elif not otp:
        contexto['error'] = 'Tu código expiró. Pide uno nuevo.'
    else:
        contexto['error'] = f'El código no coincide. Te quedan {5 - intentos} intento{"s" if 5 - intentos != 1 else ""}.'
    return render(request, 'abcpet_app/auth/verificar.html', contexto, status=400)


@require_POST
def reenviar_codigo(request):
    uid = request.session.get('signup_user_id') or request.session.get('user_id')
    user = User.objects.filter(id=uid, is_active=False).first() if uid else None
    if user is None:
        return redirect('signup')
    if time.time() - request.session.get('codigo_enviado_en', 0) < 60:
        messages.info(request, 'Espera un minuto antes de pedir otro código.')
    else:
        _enviar_codigo(request, user)
        messages.success(request, f'Te enviamos un código nuevo a {_enmascarar(user.email)}.')
    return redirect('login_step5')


def a_registro(request):
    """Rutas antiguas del registro en 5 pasos: ahora todo empieza en /signup/."""
    destino = reverse('signup')
    if request.GET:
        destino += '?' + request.GET.urlencode()
    return redirect(destino)
