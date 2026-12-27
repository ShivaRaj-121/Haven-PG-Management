import io

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image
from rest_framework.test import APIClient

from .models import Property, User


def logo_upload():
    image = io.BytesIO()
    Image.new('RGB', (800, 400), 'green').save(image, format='JPEG')
    return SimpleUploadedFile('logo.jpg', image.getvalue(), content_type='image/jpeg')


class PropertyLogoTests(TestCase):
    def setUp(self):
        self.property = Property.objects.create(name='Cedar')
        self.other = Property.objects.create(name='Maple')
        self.users = {}
        for role in User.Role.values:
            self.users[role] = User.objects.create_user(username=role, email=f'{role}@example.test',
                                                        role=role, property=self.property)
        self.client = APIClient()

    def test_owner_uploads_and_members_can_view(self):
        self.client.force_authenticate(self.users['owner'])
        response = self.client.post('/api/v1/property/logo/', {'logo': logo_upload()}, format='multipart')
        self.assertEqual(response.status_code, 200, response.content)
        self.assertTrue(response.json()['logo_url'])
        self.assertEqual(self.client.get('/api/v1/auth/me/').json()['property_logo'], response.json()['logo_url'])
        for role in User.Role.values:
            self.client.force_authenticate(self.users[role])
            result = self.client.get('/api/v1/property/logo/')
            self.assertEqual(result.status_code, 200)
            self.assertEqual(Image.open(io.BytesIO(result.content)).size, (512, 256))
            if role != 'owner':
                self.assertEqual(self.client.delete('/api/v1/property/logo/').status_code, 403)
                self.assertEqual(self.client.post('/api/v1/property/logo/', {'logo': logo_upload()}, format='multipart').status_code, 403)
        self.client.force_authenticate(self.users['owner'])
        self.assertEqual(self.client.delete('/api/v1/property/logo/').status_code, 200)
        self.assertEqual(self.client.get('/api/v1/property/logo/').status_code, 404)

    def test_invalid_images_and_other_properties(self):
        self.client.force_authenticate(self.users['owner'])
        bad = SimpleUploadedFile('logo.png', b'not an image', content_type='image/png')
        self.assertEqual(self.client.post('/api/v1/property/logo/', {'logo': bad}, format='multipart').status_code, 400)
        self.client.post('/api/v1/property/logo/', {'logo': logo_upload()}, format='multipart')
        outsider = User.objects.create_user(username='other', email='other@example.test', role='owner', property=self.other)
        self.client.force_authenticate(outsider)
        self.assertEqual(self.client.get('/api/v1/property/logo/').status_code, 404)
