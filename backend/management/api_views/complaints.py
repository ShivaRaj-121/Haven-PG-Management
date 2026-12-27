from django.db import transaction
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from ..models import Complaint, ComplaintUpdate, User
from ..serializers import ComplaintSerializer
from .common import MANAGEMENT, PropertyPermission

class ComplaintViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    permission_classes = [PropertyPermission]
    serializer_class = ComplaintSerializer

    def get_queryset(self):
        qs = Complaint.objects.filter(property_id=self.request.user.property_id).select_related('author').order_by('-created_at')
        return qs if self.request.user.role in MANAGEMENT else qs.filter(author=self.request.user)

    def perform_create(self, serializer):
        if self.request.user.role not in (User.Role.RESIDENT, User.Role.COOK):
            raise PermissionDenied('Only residents and cooks can submit complaints.')
        serializer.save(property_id=self.request.user.property_id, author=self.request.user)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def status(self, request, pk=None):
        if request.user.role not in MANAGEMENT:
            raise PermissionDenied()
        complaint = self.get_object()
        new_status = request.data.get('status')
        if new_status not in (Complaint.Status.SOON, Complaint.Status.DECLINED, Complaint.Status.SOLVED):
            raise ValidationError({'status': 'Choose a valid management status.'})
        response = str(request.data.get('response', ''))[:2000]
        complaint.status, complaint.response = new_status, response
        complaint.save()
        ComplaintUpdate.objects.create(complaint=complaint, updated_by=request.user, status=new_status, response=response)
        return Response(self.get_serializer(complaint).data)
