import builtins
from django.contrib.auth.models import AbstractUser
from django.db import models


class Property(models.Model):
    name = models.CharField(max_length=120)
    address = models.TextField(blank=True)
    logo_data = models.BinaryField(null=True, editable=False)
    logo_version = models.CharField(max_length=64, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    @builtins.property
    def logo_url(self):
        return f'/api/v1/property/logo/?v={self.logo_version}' if self.logo_version else ''

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        OWNER = 'owner', 'Owner'
        MANAGER = 'manager', 'Manager'
        COOK = 'cook', 'Cook'
        RESIDENT = 'resident', 'Resident'

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=25, blank=True)
    role = models.CharField(max_length=12, choices=Role.choices)
    property = models.ForeignKey(Property, null=True, blank=True, on_delete=models.PROTECT, related_name='members')

    @builtins.property
    def display_name(self):
        return self.get_full_name() or self.username


class Room(models.Model):
    property = models.ForeignKey(Property, on_delete=models.PROTECT, related_name='rooms')
    number = models.CharField(max_length=20)
    floor = models.PositiveSmallIntegerField(default=1)
    capacity = models.PositiveSmallIntegerField(default=2)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ['floor', 'number']
        constraints = [models.UniqueConstraint(fields=['property', 'number'], name='unique_property_room')]


class Allocation(models.Model):
    resident = models.OneToOneField(User, on_delete=models.PROTECT, related_name='allocation')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='allocations')
    bed = models.PositiveSmallIntegerField()
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['room', 'bed'], name='unique_room_bed')]


class AllocationHistory(models.Model):
    resident = models.ForeignKey(User, on_delete=models.PROTECT)
    room = models.ForeignKey(Room, on_delete=models.PROTECT)
    bed = models.PositiveSmallIntegerField()
    action = models.CharField(max_length=12)
    created_at = models.DateTimeField(auto_now_add=True)


class RentCharge(models.Model):
    resident = models.ForeignKey(User, on_delete=models.PROTECT, related_name='rent_charges')
    month = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    room_number = models.CharField(max_length=20, blank=True, default='')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['resident', 'month'], name='unique_resident_month')]


class RentPayment(models.Model):
    charge = models.ForeignKey(RentCharge, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField(auto_now_add=True)
    recorded_by = models.ForeignKey(User, on_delete=models.PROTECT)


class RentAdjustment(models.Model):
    charge = models.ForeignKey(RentCharge, on_delete=models.PROTECT, related_name='adjustments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.CharField(max_length=250)
    recorded_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)


class Complaint(models.Model):
    class Status(models.TextChoices):
        SENT = 'sent', 'Sent to management'
        SOON = 'soon', 'Will solve soon'
        DECLINED = 'declined', 'Not to be solved'
        SOLVED = 'solved', 'Solved'

    property = models.ForeignKey(Property, on_delete=models.PROTECT)
    author = models.ForeignKey(User, on_delete=models.PROTECT, related_name='complaints')
    title = models.CharField(max_length=160)
    description = models.TextField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.SENT)
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ComplaintUpdate(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.PROTECT, related_name='updates')
    updated_by = models.ForeignKey(User, on_delete=models.PROTECT)
    status = models.CharField(max_length=12, choices=Complaint.Status.choices)
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Announcement(models.Model):
    property = models.ForeignKey(Property, on_delete=models.PROTECT)
    title = models.CharField(max_length=160)
    message = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_on = models.DateField(null=True, blank=True)


class Meal(models.Model):
    class Slot(models.TextChoices):
        BREAKFAST = 'breakfast', 'Breakfast'
        LUNCH = 'lunch', 'Lunch'
        DINNER = 'dinner', 'Dinner'

    property = models.ForeignKey(Property, on_delete=models.PROTECT)
    weekday = models.PositiveSmallIntegerField()
    slot = models.CharField(max_length=12, choices=Slot.choices)
    food = models.CharField(max_length=160)

    class Meta:
        ordering = ['weekday', 'slot']
        constraints = [models.UniqueConstraint(fields=['property', 'weekday', 'slot'], name='unique_meal_slot')]


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='notifications')
    message = models.CharField(max_length=300)
    deduplication_key = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
