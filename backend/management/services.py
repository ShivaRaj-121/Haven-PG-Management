from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from .models import (Allocation, AllocationHistory, Notification, RentAdjustment, RentCharge, RentPayment, Room, User)


@transaction.atomic
def assign_bed(property_id, resident_id, room_id, bed):
    try:
        resident = User.objects.select_for_update().get(pk=resident_id, property_id=property_id,
                                                        role=User.Role.RESIDENT, is_active=True)
        room = Room.objects.select_for_update().get(pk=room_id, property_id=property_id)
    except (User.DoesNotExist, Room.DoesNotExist):
        raise ValidationError('Resident or room was not found in this property.')
    if not 1 <= bed <= room.capacity:
        raise ValidationError('Bed number must be within room capacity.')
    if Allocation.objects.filter(room=room, bed=bed).exclude(resident=resident).exists():
        raise ValidationError('This bed is already occupied.')
    previous = Allocation.objects.select_related('room').filter(resident=resident).first()
    if previous:
        AllocationHistory.objects.create(resident=resident, room=previous.room, bed=previous.bed, action='released')
        previous.delete()
    allocation = Allocation.objects.create(resident=resident, room=room, bed=bed)
    AllocationHistory.objects.create(resident=resident, room=room, bed=bed, action='assigned')
    return allocation


@transaction.atomic
def release_bed(resident):
    allocation = Allocation.objects.select_related('room').filter(resident=resident).first()
    if allocation:
        AllocationHistory.objects.create(resident=resident, room=allocation.room, bed=allocation.bed, action='released')
        allocation.delete()


def ensure_monthly_charges(property_id=None, today=None):
    today = today or timezone.localdate()
    month = today.replace(day=1)
    allocations = Allocation.objects.select_related('resident', 'room').filter(resident__is_active=True)
    if property_id:
        allocations = allocations.filter(room__property_id=property_id)
    for allocation in allocations:
        RentCharge.objects.get_or_create(resident=allocation.resident, month=month,
                                         defaults={'amount': allocation.room.monthly_rent, 'room_number': allocation.room.number})


def effective_charge(charge):
    adjustments = sum((item.amount for item in charge.adjustments.all()), Decimal('0'))
    return charge.amount + adjustments


def outstanding(charge):
    paid = sum((item.amount for item in charge.payments.all()), Decimal('0'))
    return effective_charge(charge) - paid


@transaction.atomic
def record_payment(charge_id, property_id, amount, actor):
    try:
        charge = RentCharge.objects.select_for_update().get(pk=charge_id, resident__property_id=property_id)
    except RentCharge.DoesNotExist:
        raise ValidationError('Rent charge was not found.')
    if amount <= 0 or amount > outstanding(charge):
        raise ValidationError('Payment must be positive and cannot exceed the outstanding amount.')
    return RentPayment.objects.create(charge=charge, amount=amount, recorded_by=actor)


@transaction.atomic
def adjust_charge(charge_id, property_id, amount, reason, actor):
    try:
        charge = RentCharge.objects.select_for_update().get(pk=charge_id, resident__property_id=property_id)
    except RentCharge.DoesNotExist:
        raise ValidationError('Rent charge was not found.')
    if amount == 0 or outstanding(charge) + amount < 0:
        raise ValidationError('Adjustment must be nonzero and cannot reduce the charge below payments received.')
    return RentAdjustment.objects.create(charge=charge, amount=amount, reason=reason, recorded_by=actor)


def send_rent_reminders(today=None, property_id=None):
    today = today or timezone.localdate()
    if today.day > 7:
        return 0
    ensure_monthly_charges(property_id, today)
    charges = RentCharge.objects.filter(month=today.replace(day=1), resident__is_active=True)
    if property_id:
        charges = charges.filter(resident__property_id=property_id)
    count = 0
    for charge in charges:
        balance = outstanding(charge)
        if balance > 0:
            _, created = Notification.objects.get_or_create(
                deduplication_key=f'rent-{charge.pk}', defaults={'user': charge.resident,
                'message': f'Rent for {charge.month:%B %Y} is due. Outstanding balance ₹{balance:.2f}.'})
            count += int(created)
    return count
