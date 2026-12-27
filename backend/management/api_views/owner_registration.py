import json
from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST
from rest_framework import serializers
from ..models import Property, User
from ..serializers import UserSerializer


class OwnerRegistrationSerializer(serializers.Serializer):
    property_name = serializers.CharField(max_length=120)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default='')
    phone = serializers.CharField(max_length=25, required=False, allow_blank=True, default='')
    email = serializers.EmailField(max_length=150)
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=1024)
    confirmation = serializers.CharField(write_only=True, trim_whitespace=False, max_length=1024)

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists() or User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirmation']:
            raise serializers.ValidationError({'confirmation': 'Passwords do not match.'})
        candidate = User(username=attrs['email'], email=attrs['email'],
                         first_name=attrs['first_name'], last_name=attrs['last_name'])
        try:
            validate_password(attrs['password'], candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': list(exc.messages)})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        property_name = validated_data.pop('property_name')
        password = validated_data.pop('password')
        validated_data.pop('confirmation')
        email = validated_data['email']
        property = Property.objects.create(name=property_name)
        return User.objects.create_user(username=email, password=password, role=User.Role.OWNER,
                                        property=property, **validated_data)


@require_POST
@csrf_protect
def register_owner(request):
    key = f'owner-registration:{request.META.get("REMOTE_ADDR", "unknown")}'
    attempts = cache.get(key, 0)
    if attempts >= 10:
        return JsonResponse({'detail': 'Too many registration attempts. Try again later.'}, status=429)
    cache.set(key, attempts + 1, 3600)
    try:
        data = json.loads(request.body)
    except ValueError:
        return JsonResponse({'detail': 'Invalid request.'}, status=400)
    serializer = OwnerRegistrationSerializer(data=data)
    if not serializer.is_valid():
        return JsonResponse(serializer.errors, status=400)
    try:
        user = serializer.save()
    except IntegrityError:
        return JsonResponse({'email': ['An account with this email already exists.']}, status=400)
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    return JsonResponse({'user': UserSerializer(user).data, 'property': user.property.name, 'property_logo': user.property.logo_url,
                         'timezone': settings.TIME_ZONE}, status=201)
