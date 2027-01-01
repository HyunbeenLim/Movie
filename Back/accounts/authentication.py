import hashlib
import secrets
from datetime import timedelta

from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import LoginSession

IDLE = timedelta(hours=2)
REMEMBER = timedelta(days=14)


def digest(key):
    return hashlib.sha256(key.encode()).hexdigest()


def issue(user, remember):
    now = timezone.now()
    LoginSession.objects.filter(expires_at__lte=now).delete()
    key = secrets.token_urlsafe(32)
    session = LoginSession.objects.create(
        digest=digest(key), user=user, password_stamp=user.get_session_auth_hash(),
        remember=remember, expires_at=now + (REMEMBER if remember else IDLE),
    )
    return key, session


class SessionTokenAuthentication(TokenAuthentication):
    def authenticate_credentials(self, key):
        now = timezone.now()
        session = LoginSession.objects.select_related("user").filter(
            pk=digest(key), expires_at__gt=now, user__is_active=True,
        ).first()
        if not session or session.password_stamp != session.user.get_session_auth_hash():
            raise AuthenticationFailed("로그인이 만료됐어요. 다시 로그인해 주세요.")
        if not session.remember:
            expiry = now + IDLE
            LoginSession.objects.filter(pk=session.pk, expires_at__lt=expiry).update(expires_at=expiry)
            session.expires_at = expiry
        return session.user, session
