from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers
from .models import (Allocation, Announcement, Complaint, ComplaintUpdate, Meal, Notification,
                     Property, RentCharge, Room, User)
from .services import effective_charge, outstanding


class PropertySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Property
        fields = ['name', 'logo_url']
        read_only_fields = ['logo_url']
        extra_kwargs = {'name': {'trim_whitespace': True, 'allow_blank': False}}


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, trim_whitespace=False)
    email = serializers.EmailField(max_length=150)
    name = serializers.CharField(source='display_name', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'name', 'first_name', 'last_name', 'email', 'phone', 'role', 'password', 'is_active']
        read_only_fields = ['id', 'role', 'is_active']

    def validate(self, attrs):
        if 'email' in attrs:
            attrs['email'] = attrs['email'].strip().lower()
            existing = User.objects.filter(email__iexact=attrs['email'])
            usernames = User.objects.filter(username__iexact=attrs['email'])
            if self.instance:
                existing = existing.exclude(pk=self.instance.pk)
                usernames = usernames.exclude(pk=self.instance.pk)
            if existing.exists() or usernames.exists():
                raise serializers.ValidationError({'email': 'An account with this email already exists.'})
        if not self.instance and not attrs.get('password'):
            raise serializers.ValidationError({'password': 'A password is required.'})
        if attrs.get('password'):
            try:
                validate_password(attrs['password'])
            except DjangoValidationError as exc:
                raise serializers.ValidationError({'password': list(exc.messages)})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        email = validated_data['email'].strip().lower()
        validated_data['email'] = email
        try:
            with transaction.atomic():
                return User.objects.create_user(username=email, password=password, **validated_data)
        except IntegrityError:
            raise serializers.ValidationError({'email': 'An account with this email already exists.'})

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        if 'email' in validated_data:
            instance.username = validated_data['email']
        for field, value in validated_data.items():
            setattr(instance, field, value)
        if password:
            instance.set_password(password)
        try:
            with transaction.atomic():
                instance.save()
        except IntegrityError:
            raise serializers.ValidationError({'email': 'An account with this email already exists.'})
        return instance


class AllocationSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='resident.display_name', read_only=True)
    phone = serializers.CharField(source='resident.phone', read_only=True)
    room_number = serializers.CharField(source='room.number', read_only=True)

    class Meta:
        model = Allocation
        fields = ['id', 'resident', 'name', 'phone', 'room', 'room_number', 'bed']
        read_only_fields = ['id']


class RoomSerializer(serializers.ModelSerializer):
    occupants = AllocationSerializer(source='allocations', many=True, read_only=True)

    class Meta:
        model = Room
        fields = ['id', 'number', 'floor', 'capacity', 'monthly_rent', 'occupants']
        extra_kwargs = {'capacity': {'min_value': 1}, 'monthly_rent': {'min_value': 0}}

    def validate_capacity(self, value):
        if self.instance and self.instance.allocations.filter(bed__gt=value).exists():
            raise serializers.ValidationError('Capacity cannot be below an occupied bed number.')
        return value

    def validate(self, attrs):
        number = attrs.get('number', self.instance.number if self.instance else None)
        property_id = self.context['request'].user.property_id
        existing = Room.objects.filter(property_id=property_id, number=number)
        if self.instance:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise serializers.ValidationError({'number': 'This room number already exists.'})
        return attrs


class ComplaintSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.display_name', read_only=True)

    class Meta:
        model = Complaint
        fields = ['id', 'title', 'description', 'author_name', 'status', 'response', 'created_at', 'updated_at']
        read_only_fields = ['id', 'author_name', 'status', 'response', 'created_at', 'updated_at']


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ['id', 'title', 'message', 'created_at', 'expires_on']
        read_only_fields = ['id', 'created_at']


class MealSerializer(serializers.ModelSerializer):
    class Meta:
        model = Meal
        fields = ['id', 'weekday', 'slot', 'food']
        extra_kwargs = {'weekday': {'min_value': 0, 'max_value': 6}}

    def validate(self, attrs):
        weekday = attrs.get('weekday', self.instance.weekday if self.instance else None)
        slot = attrs.get('slot', self.instance.slot if self.instance else None)
        existing = Meal.objects.filter(property_id=self.context['request'].user.property_id, weekday=weekday, slot=slot)
        if self.instance:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise serializers.ValidationError('This meal slot already exists.')
        return attrs


class RentChargeSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='resident.display_name', read_only=True)
    balance = serializers.SerializerMethodField()
    amount = serializers.SerializerMethodField()
    payments = serializers.SerializerMethodField()
    adjustments = serializers.SerializerMethodField()

    class Meta:
        model = RentCharge
        fields = ['id', 'resident', 'name', 'room_number', 'month', 'amount', 'balance', 'payments', 'adjustments']

    def get_amount(self, obj):
        return f'{effective_charge(obj):.2f}'

    def get_payments(self, obj):
        return [{'amount': f'{p.amount:.2f}', 'paid_at': p.paid_at} for p in obj.payments.all()]

    def get_adjustments(self, obj):
        return [{'amount': f'{a.amount:.2f}', 'reason': a.reason, 'created_at': a.created_at} for a in obj.adjustments.all()]

    def get_balance(self, obj):
        return f'{outstanding(obj):.2f}'


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'message', 'created_at', 'read_at']
