from django.utils import timezone
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import Notification
from ..serializers import NotificationSerializer
from .common import PropertyPermission

class NotificationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    permission_classes = [PropertyPermission]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    @action(detail=True, methods=['post'])
    def read(self, request, pk=None):
        notification = self.get_object()
        notification.read_at = timezone.now()
        notification.save(update_fields=['read_at'])
        return Response(self.get_serializer(notification).data)
