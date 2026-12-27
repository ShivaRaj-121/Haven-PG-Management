import json
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.core.cache import cache
from django.db import transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import User
from ..serializers import UserSerializer
from ..services import release_bed
from .common import MANAGEMENT, PropertyPermission

@require_GET
@ensure_csrf_cookie
def csrf_token(request):
    return JsonResponse({'csrfToken': get_token(request)})


@require_POST
@csrf_protect
def sign_in(request):
    key = f'login:{request.META.get("REMOTE_ADDR", "unknown")}'
    if cache.get(key, 0) >= 10:
        return JsonResponse({'detail': 'Too many attempts. Try again in a minute.'}, status=429)
    try:
        data = json.loads(request.body)
        email = str(data.get('email', '')).strip().lower()
        password = data.get('password', '')
        if not isinstance(password, str):
            raise ValueError('Invalid password')
    except (ValueError, AttributeError):
        return JsonResponse({'detail': 'Invalid request.'}, status=400)
    user = authenticate(request, username=email, password=password)
    if not user or not user.is_active or not user.property_id:
        cache.set(key, cache.get(key, 0) + 1, 60)
        return JsonResponse({'detail': 'Email or password is incorrect.'}, status=401)
    cache.delete(key)
    login(request, user)
    return JsonResponse({'user': UserSerializer(user).data, 'property': user.property.name,
                         'property_logo': user.property.logo_url, 'timezone': settings.TIME_ZONE})


@require_POST
@csrf_protect
def sign_out(request):
    logout(request)
    return JsonResponse({'detail': 'Signed out.'})


class MeView(APIView):
    permission_classes = [PropertyPermission]

    def get(self, request):
        return Response({'user': UserSerializer(request.user).data, 'property': request.user.property.name,
                         'property_logo': request.user.property.logo_url, 'timezone': settings.TIME_ZONE})


class MemberViewSet(viewsets.ModelViewSet):
    permission_classes = [PropertyPermission]
    serializer_class = UserSerializer
    roles = MANAGEMENT
    member_role = None

    def get_queryset(self):
        return User.objects.filter(property_id=self.request.user.property_id, role=self.member_role, is_active=True)

    def perform_create(self, serializer):
        serializer.save(property_id=self.request.user.property_id, role=self.member_role)

    @transaction.atomic
    def perform_destroy(self, instance):
        if instance.role == User.Role.RESIDENT:
            release_bed(instance)
        instance.is_active = False
        instance.save(update_fields=['is_active'])


class ManagerViewSet(MemberViewSet):
    roles = (User.Role.OWNER,)
    member_role = User.Role.MANAGER


class ResidentViewSet(MemberViewSet):
    member_role = User.Role.RESIDENT


class CookViewSet(MemberViewSet):
    member_role = User.Role.COOK
