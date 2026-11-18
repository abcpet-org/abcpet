"""Recuerda quién hace la petición, para registrar quién subió cada archivo privado."""
import contextvars

_usuario = contextvars.ContextVar('abcpet_usuario_actual', default=None)


def usuario_actual():
    return _usuario.get()


class UsuarioActualMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        token = _usuario.set(user if user is not None and user.is_authenticated else None)
        try:
            return self.get_response(request)
        finally:
            _usuario.reset(token)
