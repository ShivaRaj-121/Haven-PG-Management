import json
import logging
from urllib.parse import urlencode
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.http import JsonResponse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST
from ..models import User

logger = logging.getLogger(__name__)
RESET_MESSAGE = 'If an active account matches that email, a password reset link will be sent.'
INVALID_LINK = 'This reset link is invalid or has expired. Request a new link.'


@require_POST
@csrf_protect
def request_password_reset(request):
    key = f'password-reset:{request.META.get("REMOTE_ADDR", "unknown")}'
    attempts = cache.get(key, 0)
    if attempts >= 5:
        return JsonResponse({'detail': 'Too many requests. Please try again later.'}, status=429)
    cache.set(key, attempts + 1, 3600)
    try:
        data = json.loads(request.body)
        email = data.get('email', '')
        if not isinstance(email, str) or len(email) > 254:
            raise ValueError()
        email = email.strip().lower()
    except (ValueError, AttributeError):
        return JsonResponse({'detail': 'Invalid request.'}, status=400)
    user = User.objects.filter(email__iexact=email, is_active=True).first()
    if user and user.has_usable_password():
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        link = f'{settings.PASSWORD_RESET_FRONTEND_URL}#{urlencode({"uid": uid, "token": token})}'
        try:
            send_mail('Reset your Haven password',
                f'A password reset was requested for your Haven account.\n\n{link}\n\n'
                'If you did not request this, you can ignore this email.',
                settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)
        except Exception:
            logger.exception('Password reset email delivery failed.')
    return JsonResponse({'detail': RESET_MESSAGE})


@require_POST
@csrf_protect
def confirm_password_reset(request):
    try:
        data = json.loads(request.body)
        uid, token = data.get('uid', ''), data.get('token', '')
        password, confirmation = data.get('password', ''), data.get('confirmation', '')
        if not all(isinstance(value, str) for value in (uid, token, password, confirmation)):
            raise ValueError()
        if len(uid) > 100 or len(token) > 200 or len(password) > 1024:
            raise ValueError()
        user = User.objects.get(pk=urlsafe_base64_decode(uid).decode(), is_active=True)
    except (ValueError, TypeError, OverflowError, UnicodeDecodeError, User.DoesNotExist, AttributeError):
        return JsonResponse({'detail': INVALID_LINK}, status=400)
    if not default_token_generator.check_token(user, token):
        return JsonResponse({'detail': INVALID_LINK}, status=400)
    if password != confirmation:
        return JsonResponse({'detail': 'Passwords do not match.'}, status=400)
    try:
        validate_password(password, user)
    except ValidationError as exc:
        return JsonResponse({'detail': ' '.join(exc.messages)}, status=400)
    user.set_password(password)
    user.save(update_fields=['password'])
    return JsonResponse({'detail': 'Password updated. You can now sign in.'})
