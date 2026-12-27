from urllib.parse import parse_qs, urlsplit
from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from .models import Property, User


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
                   PASSWORD_RESET_FRONTEND_URL='http://127.0.0.1:5173/reset-password')
class PasswordResetTests(TestCase):
    def setUp(self):
        cache.clear()
        property = Property.objects.create(name='Test property')
        self.user = User.objects.create_user(username='owner@example.test', email='owner@example.test',
            password='OriginalPass2026!', role=User.Role.OWNER, property=property)

    def test_reset_link_and_single_use(self):
        client = Client()
        response = client.post('/api/v1/auth/password-reset/', {'email': self.user.email}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        link = next(line for line in mail.outbox[0].body.splitlines() if line.startswith('http'))
        params = parse_qs(urlsplit(link).fragment)
        payload = {'uid': params['uid'][0], 'token': params['token'][0],
                   'password': 'NewStrongPass2026!', 'confirmation': 'NewStrongPass2026!'}
        mismatch = client.post('/api/v1/auth/password-reset/confirm/', {**payload, 'confirmation': 'different'}, content_type='application/json')
        self.assertEqual(mismatch.status_code, 400)
        result = client.post('/api/v1/auth/password-reset/confirm/', payload, content_type='application/json')
        self.assertEqual(result.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewStrongPass2026!'))
        self.assertEqual(client.post('/api/v1/auth/password-reset/confirm/', payload, content_type='application/json').status_code, 400)

    def test_unknown_email_and_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post('/api/v1/auth/password-reset/', {'email': self.user.email}, content_type='application/json').status_code, 403)
        client.get('/api/v1/auth/csrf/')
        token = client.cookies['csrftoken'].value
        known = client.post('/api/v1/auth/password-reset/', {'email': self.user.email}, content_type='application/json', HTTP_X_CSRFTOKEN=token)
        unknown = client.post('/api/v1/auth/password-reset/', {'email': 'missing@example.test'}, content_type='application/json', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(known.json(), unknown.json())
        self.assertEqual(len(mail.outbox), 1)
