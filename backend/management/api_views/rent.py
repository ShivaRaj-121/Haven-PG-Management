from decimal import Decimal
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import RentCharge
from ..serializers import RentChargeSerializer
from ..services import adjust_charge, ensure_monthly_charges, record_payment, send_rent_reminders
from .common import MANAGEMENT, PropertyPermission

class RentViewSet(viewsets.GenericViewSet):
    permission_classes = [PropertyPermission]
    roles = MANAGEMENT

    def list(self, request):
        ensure_monthly_charges(request.user.property_id)
        charges = RentCharge.objects.filter(resident__property_id=request.user.property_id).select_related('resident').prefetch_related('payments', 'adjustments').order_by('-month', 'resident__first_name')
        return Response(RentChargeSerializer(charges, many=True).data)

    @action(detail=False, methods=['post'])
    def payment(self, request):
        class PaymentInput(serializers.Serializer):
            charge = serializers.IntegerField(min_value=1)
            amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
        data = PaymentInput(data=request.data)
        data.is_valid(raise_exception=True)
        payment = record_payment(data.validated_data['charge'], request.user.property_id, data.validated_data['amount'], request.user)
        return Response({'id': payment.pk}, status=201)

    @action(detail=False, methods=['post'])
    def adjustment(self, request):
        class AdjustmentInput(serializers.Serializer):
            charge = serializers.IntegerField(min_value=1)
            amount = serializers.DecimalField(max_digits=10, decimal_places=2)
            reason = serializers.CharField(max_length=250)
        data = AdjustmentInput(data=request.data)
        data.is_valid(raise_exception=True)
        adjustment = adjust_charge(data.validated_data['charge'], request.user.property_id,
            data.validated_data['amount'], data.validated_data['reason'], request.user)
        return Response({'id': adjustment.pk}, status=201)

    @action(detail=False, methods=['post'])
    def reminders(self, request):
        count = send_rent_reminders(property_id=request.user.property_id)
        return Response({'count': count, 'detail': 'Reminders are sent during the first seven days of the month.'})
