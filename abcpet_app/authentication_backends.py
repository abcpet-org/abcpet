from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q


class EmailAuthBackend(ModelBackend):
    """Permite iniciar sesión con el correo (sin distinguir mayúsculas) o con el nombre de usuario.
    Respeta is_active como ModelBackend: una cuenta sin verificar no inicia sesión."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None
        User = get_user_model()
        user = (User.objects.filter(Q(email__iexact=username) | Q(username__iexact=username))
                .order_by('-is_active', '-last_login').first())
        if user is None:
            User().set_password(password)  # mismo costo de tiempo que un intento real
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
