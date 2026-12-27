from django.test import Client, TestCase
from .models import Property, User


class OwnerRegistrationTests(TestCase):
    def setUp(self):
        self.payload = {'property_name': 'Cedar House', 'first_name': 'Asha', 'last_name': 'Rao',
                        'email': 'asha@example.test', 'phone': '9876543210',
                        'password': 'StrongOwnerPass2026!', 'confirmation': 'StrongOwnerPass2026!'}

    def register(self, payload):
        return self.client.post('/api/v1/auth/register-owner/', payload, content_type='application/json')

    def test_registration_creates_isolated_owner_and_signs_in(self):
        response = self.register({**self.payload, 'role': 'manager', 'property': 999})
        self.assertEqual(response.status_code, 201, response.content)
        user = User.objects.get(email=self.payload['email'])
        self.assertEqual(user.role, User.Role.OWNER)
        self.assertEqual(user.property.name, 'Cedar House')
        self.assertTrue(user.check_password(self.payload['password']))
        self.assertNotIn('password', response.json()['user'])
        self.assertEqual(self.client.get('/api/v1/auth/me/').json()['property'], 'Cedar House')
        self.assertEqual(self.register(self.payload).status_code, 400)
        self.assertEqual(Property.objects.count(), 1)

    def test_invalid_password_does_not_create_property(self):
        self.assertEqual(self.register({**self.payload, 'confirmation': 'different'}).status_code, 400)
        self.assertEqual(self.register({**self.payload, 'password': '123', 'confirmation': '123'}).status_code, 400)
        self.assertFalse(Property.objects.exists())
        self.assertFalse(User.objects.exists())

    def test_csrf_is_required(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post('/api/v1/auth/register-owner/', self.payload, content_type='application/json').status_code, 403)
        client.get('/api/v1/auth/csrf/')
        token = client.cookies['csrftoken'].value
        response = client.post('/api/v1/auth/register-owner/', self.payload, content_type='application/json', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 201)
