import hashlib
import io
import warnings

from django.http import HttpResponse, Http404
from PIL import Image, ImageOps, UnidentifiedImageError
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import User
from ..serializers import PropertySettingsSerializer
from .common import PropertyPermission


class PropertySettingsView(APIView):
    permission_classes = [PropertyPermission]
    roles = (User.Role.OWNER,)

    def get(self, request):
        return Response(PropertySettingsSerializer(request.user.property).data)

    def patch(self, request):
        serializer = PropertySettingsSerializer(request.user.property, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PropertyLogoView(APIView):
    permission_classes = [PropertyPermission]
    parser_classes = [MultiPartParser, FormParser]

    @property
    def roles(self):
        return None if self.request.method == 'GET' else (User.Role.OWNER,)

    def get(self, request):
        logo = request.user.property.logo_data
        if not logo:
            raise Http404
        response = HttpResponse(bytes(logo), content_type='image/png')
        response['Cache-Control'] = 'private, no-store'
        response['X-Content-Type-Options'] = 'nosniff'
        return response

    def post(self, request):
        upload = request.FILES.get('logo')
        if not upload or upload.size > 2 * 1024 * 1024:
            raise ValidationError({'logo': 'Choose an image under 2 MB.'})
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                with Image.open(upload) as image:
                    if image.format not in ('PNG', 'JPEG', 'WEBP') or image.width * image.height > 16_000_000:
                        raise ValueError('Unsupported image')
                    image.load()
                    logo = ImageOps.exif_transpose(image).convert('RGBA')
                    logo.thumbnail((512, 512), Image.Resampling.LANCZOS)
                    output = io.BytesIO()
                    logo.save(output, format='PNG')
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
            raise ValidationError({'logo': 'Choose a valid PNG, JPEG or WebP image up to 16 megapixels.'})
        data = output.getvalue()
        property = request.user.property
        property.logo_data = data
        property.logo_version = hashlib.sha256(data).hexdigest()
        property.save(update_fields=['logo_data', 'logo_version'])
        return Response(PropertySettingsSerializer(property).data)

    def delete(self, request):
        property = request.user.property
        property.logo_data = None
        property.logo_version = ''
        property.save(update_fields=['logo_data', 'logo_version'])
        return Response(PropertySettingsSerializer(property).data)
