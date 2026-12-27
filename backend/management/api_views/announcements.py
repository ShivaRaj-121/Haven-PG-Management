from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from ..models import Announcement
from ..serializers import AnnouncementSerializer
from .common import MANAGEMENT, PropertyPermission, PropertyViewSet

class AnnouncementViewSet(PropertyViewSet):
    queryset = Announcement.objects.all().order_by('-created_at')
    serializer_class = AnnouncementSerializer
    roles = None

    def get_permissions(self):
        return [PropertyPermission()]

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method not in ('GET', 'HEAD', 'OPTIONS') and request.user.role not in MANAGEMENT:
            raise PermissionDenied()

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role not in MANAGEMENT:
            from django.db.models import Q
            qs = qs.filter(Q(expires_on__isnull=True) | Q(expires_on__gte=timezone.localdate()))
        return qs

    def perform_create(self, serializer):
        serializer.save(property_id=self.request.user.property_id, created_by=self.request.user)
