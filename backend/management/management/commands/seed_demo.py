from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from management.models import (Announcement, Complaint, Meal, Property, RentPayment, Room, User)
from management.services import assign_bed, ensure_monthly_charges


class Command(BaseCommand):
    help = 'Create a local demonstration property and role accounts.'

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('Demo data is available only in debug mode.')
        if User.objects.filter(email='owner@haven.test').exists():
            self.stdout.write('Demo accounts already exist. No changes made.')
            return
        property, _ = Property.objects.get_or_create(name='Maple Residency', defaults={'address': 'Bengaluru'})
        password = 'HavenDemo2026!'

        def make_user(email, first, last, role, phone):
            return User.objects.create_user(username=email, email=email, password=password, first_name=first,
                last_name=last, role=role, property=property, phone=phone)

        owner = make_user('owner@haven.test', 'Ananya', 'Rao', User.Role.OWNER, '9876543200')
        make_user('manager@haven.test', 'Vikram', 'Shah', User.Role.MANAGER, '9876543201')
        make_user('cook@haven.test', 'Meena', 'Devi', User.Role.COOK, '9876543202')
        names = [('Aarav', 'Patel'), ('Neha', 'Kapoor'), ('Rohan', 'Mehta'), ('Isha', 'Nair'),
                 ('Kabir', 'Das'), ('Priya', 'Reddy'), ('Aditya', 'Joshi'), ('Sara', 'Khan'),
                 ('Dev', 'Sharma'), ('Anika', 'Menon'), ('Arjun', 'Rao')]
        residents = [make_user(f'resident{i+1}@haven.test', first, last, User.Role.RESIDENT, f'987654{3300+i}')
                     for i, (first, last) in enumerate(names)]
        rooms = [Room.objects.create(property=property, number=str(floor*100+number), floor=floor,
                    capacity=2, monthly_rent=Decimal('8500') if floor == 1 else Decimal('9500'))
                 for floor in (1, 2) for number in (1, 2, 3)]
        index = 0
        for room in rooms:
            for bed in range(1, 3):
                if index < len(residents):
                    assign_bed(property.pk, residents[index].pk, room.pk, bed)
                    index += 1
        ensure_monthly_charges(property.pk)
        for resident in residents[:7]:
            charge = resident.rent_charges.first()
            RentPayment.objects.create(charge=charge, amount=charge.amount, recorded_by=owner)
        Complaint.objects.create(property=property, author=residents[2], title='Water pressure in the bathroom',
                                 description='The water pressure has been low since yesterday.')
        Complaint.objects.create(property=property, author=residents[7], title='Corridor light needs repair',
                                 description='The second-floor corridor light is flickering.', status=Complaint.Status.SOON)
        Announcement.objects.create(property=property, title='Monthly maintenance',
            message='Water tank cleaning is scheduled for Sunday, 10 AM to 12 PM.', created_by=owner,
            expires_on=timezone.localdate() + timedelta(days=14))
        Announcement.objects.create(property=property, title='Common area hours',
            message='The common lounge is open from 7 AM to 10 PM daily.', created_by=owner)
        foods = [('Idli & sambar', 'Rice, dal & sabzi', 'Chapati & paneer'),
                 ('Vegetable poha', 'Lemon rice', 'Roti & mixed veg'),
                 ('Upma', 'Curd rice', 'Khichdi'), ('Dosa', 'Rice & rajma', 'Chapati & dal'),
                 ('Oats & fruit', 'Veg pulao', 'Roti & chana'), ('Aloo paratha', 'Rice & curry', 'Dosa'),
                 ('Pongal', 'Rice & sambar', 'Chapati & veg')]
        for day, meals in enumerate(foods):
            for slot, food in zip(('breakfast', 'lunch', 'dinner'), meals):
                Meal.objects.create(property=property, weekday=day, slot=slot, food=food)
        self.stdout.write(self.style.SUCCESS('Demo ready. Sign in with owner@haven.test / HavenDemo2026!'))
