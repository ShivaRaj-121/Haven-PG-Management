from rest_framework import viewsets
from rest_framework.permissions import BasePermission
from ..models import User

MANAGEMENT = (User.Role.OWNER, User.Role.MANAGER)


class PropertyPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.is_active and request.user.property_id
                    and (not getattr(view, 'roles', None) or request.user.role in view.roles))


class PropertyViewSet(viewsets.ModelViewSet):
    permission_classes = [PropertyPermission]
    roles = MANAGEMENT

    def get_queryset(self):
        return super().get_queryset().filter(property_id=self.request.user.property_id)

    def perform_create(self, serializer):
        serializer.save(property_id=self.request.user.property_id)
