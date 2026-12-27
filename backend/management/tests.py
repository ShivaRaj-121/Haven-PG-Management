from datetime import date
from decimal import Decimal
from django.test import TestCase, Client
from django.contrib.auth import authenticate
from rest_framework.test import APIClient
from .models import (Allocation, Complaint, Meal, Notification, Property, RentCharge, Room, User)
from .services import adjust_charge, assign_bed, ensure_monthly_charges, outstanding, record_payment, send_rent_reminders


class ManagementApiTests(TestCase):
    def setUp(self):
        self.property = Property.objects.create(name='Maple')
        self.other = Property.objects.create(name='Other')
        self.users = {}
        for role in User.Role.values:
            email = f'{role}@example.test'
            self.users[role] = User.objects.create_user(username=email, email=email, password='StrongPass2026!',
                first_name=role.title(), role=role, property=self.property)
        self.room = Room.objects.create(property=self.property, number='101', floor=1, capacity=2, monthly_rent=8500)
        self.other_room = Room.objects.create(property=self.other, number='101', floor=1, capacity=1, monthly_rent=7000)
        self.client = APIClient()

    def role(self, role):
        self.client.force_authenticate(self.users[role])

    def test_csrf_login_and_logout(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post('/api/v1/auth/login/', {'email': 'owner@example.test', 'password': 'StrongPass2026!'}, content_type='application/json').status_code, 403)
        client.get('/api/v1/auth/csrf/')
        token = client.cookies['csrftoken'].value
        result = client.post('/api/v1/auth/login/', {'email': 'owner@example.test', 'password': 'StrongPass2026!'}, content_type='application/json', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(client.get('/api/v1/auth/me/').json()['user']['role'], 'owner')
        client.get('/api/v1/auth/csrf/')
        self.assertEqual(client.post('/api/v1/auth/logout/', HTTP_X_CSRFTOKEN=client.cookies['csrftoken'].value).status_code, 200)

    def test_management_scoping_and_manager_permissions(self):
        self.role('manager')
        rooms = self.client.get('/api/v1/rooms/')
        self.assertEqual(rooms.status_code, 200)
        self.assertEqual([r['id'] for r in rooms.json()], [self.room.pk])
        self.assertEqual(self.client.get('/api/v1/managers/').status_code, 403)
        self.assertEqual(self.client.patch(f'/api/v1/rooms/{self.other_room.pk}/', {'number': '999'}).status_code, 404)
        self.role('owner')
        created = self.client.post('/api/v1/managers/', {'first_name': 'New', 'email': 'new@example.test', 'phone': '1234567890', 'password': 'StrongPass2026!'}, format='json')
        self.assertEqual(created.status_code, 201, created.content)
        self.assertNotIn('password', created.json())
        self.assertEqual(self.client.delete(f'/api/v1/managers/{created.json()["id"]}/').status_code, 204)
        self.assertFalse(User.objects.get(pk=created.json()['id']).is_active)

    def test_allocation_and_roommate_privacy(self):
        resident = self.users['resident']
        assign_bed(self.property.pk, resident.pk, self.room.pk, 1)
        self.role('owner')
        response = self.client.post('/api/v1/allocations/', {'resident': resident.pk, 'room': self.other_room.pk, 'bed': 1}, format='json')
        self.assertEqual(response.status_code, 400)
        response = self.client.post('/api/v1/allocations/', {'resident': resident.pk, 'room': self.room.pk, 'bed': 3}, format='json')
        self.assertEqual(response.status_code, 400)
        self.role('resident')
        self.assertEqual(self.client.get('/api/v1/rooms/').status_code, 403)
        self.assertEqual(self.client.get('/api/v1/my-room/').json()['room'], '101')
        self.assertEqual(Allocation.objects.count(), 1)

    def test_complaint_status_and_announcements(self):
        self.role('resident')
        complaint = self.client.post('/api/v1/complaints/', {'title': 'Water', 'description': 'Low pressure'}, format='json')
        self.assertEqual(complaint.status_code, 201)
        self.assertEqual(complaint.json()['status'], 'sent')
        pk = complaint.json()['id']
        self.assertEqual(self.client.post(f'/api/v1/complaints/{pk}/status/', {'status': 'solved'}, format='json').status_code, 403)
        self.role('manager')
        self.assertEqual(self.client.post(f'/api/v1/complaints/{pk}/status/', {'status': 'soon', 'response': 'Checking today'}, format='json').status_code, 200)
        announcement = self.client.post('/api/v1/announcements/', {'title': 'Cleaning', 'message': 'Sunday'}, format='json')
        self.assertEqual(announcement.status_code, 201, announcement.content)
        self.role('resident')
        self.assertEqual(self.client.get('/api/v1/complaints/').json()[0]['status'], 'soon')
        self.assertEqual(len(self.client.get('/api/v1/announcements/').json()), 1)
        self.assertEqual(self.client.post('/api/v1/announcements/', {'title': 'No', 'message': 'No'}, format='json').status_code, 403)

    def test_cook_can_only_exchange_meals(self):
        first = Meal.objects.create(property=self.property, weekday=0, slot='breakfast', food='Idli')
        second = Meal.objects.create(property=self.property, weekday=0, slot='lunch', food='Rice')
        self.role('cook')
        self.assertEqual(self.client.patch(f'/api/v1/food-menu/{first.pk}/', {'food': 'Dosa'}).status_code, 403)
        result = self.client.post('/api/v1/food-menu/exchange/', {'first': first.pk, 'second': second.pk}, format='json')
        self.assertEqual(result.status_code, 200, result.content)
        first.refresh_from_db()
        self.assertEqual(first.food, 'Rice')

    def test_rent_and_reminders_are_deduplicated(self):
        resident = self.users['resident']
        assign_bed(self.property.pk, resident.pk, self.room.pk, 1)
        ensure_monthly_charges(self.property.pk, date(2026, 12, 1))
        charge = RentCharge.objects.get(resident=resident, month=date(2026, 12, 1))
        record_payment(charge.pk, self.property.pk, Decimal('1000'), self.users['owner'])
        adjust_charge(charge.pk, self.property.pk, Decimal('-500'), 'Maintenance credit', self.users['owner'])
        self.assertEqual(outstanding(charge), Decimal('7000'))
        self.assertEqual(send_rent_reminders(date(2026, 12, 2), self.property.pk), 1)
        self.assertEqual(send_rent_reminders(date(2026, 12, 3), self.property.pk), 0)
        self.assertEqual(send_rent_reminders(date(2026, 12, 8), self.property.pk), 0)
        self.assertEqual(Notification.objects.filter(user=resident).count(), 1)
        self.role('owner')
        self.assertEqual(self.client.get('/api/v1/rent/').status_code, 200)
        self.assertEqual(Complaint.objects.count(), 0)

    def test_role_endpoints_and_room_validation(self):
        for role in User.Role.values:
            self.role(role)
            for endpoint in ('announcements/', 'complaints/', 'notifications/'):
                self.assertEqual(self.client.get(f'/api/v1/{endpoint}').status_code, 200, (role, endpoint))
        self.role('manager')
        duplicate = self.client.post('/api/v1/rooms/', {'number': '101', 'floor': 1, 'capacity': 2, 'monthly_rent': '8500'}, format='json')
        self.assertEqual(duplicate.status_code, 400, duplicate.content)
        self.assertEqual(self.client.post('/api/v1/managers/', {}, format='json').status_code, 403)
        self.role('resident')
        self.assertEqual(self.client.get('/api/v1/rent/').status_code, 403)

    def test_owner_can_rename_property_and_resident_only_views_food(self):
        self.role('owner')
        response = self.client.patch('/api/v1/property/', {'name': 'New Maple'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.property.refresh_from_db()
        self.assertEqual(self.property.name, 'New Maple')
        self.assertEqual(self.client.patch('/api/v1/property/', {'name': '   '}, format='json').status_code, 400)
        self.role('manager')
        self.assertEqual(self.client.patch('/api/v1/property/', {'name': 'Other'}, format='json').status_code, 403)
        meal = Meal.objects.create(property=self.property, weekday=0, slot='breakfast', food='Idli')
        self.role('resident')
        self.assertEqual(self.client.get('/api/v1/food-menu/').json()[0]['food'], 'Idli')
        self.assertEqual(self.client.patch(f'/api/v1/food-menu/{meal.pk}/', {'food': 'Dosa'}, format='json').status_code, 403)
        self.assertEqual(self.client.post('/api/v1/food-menu/exchange/', {'first': meal.pk, 'second': 99}, format='json').status_code, 403)

    def test_member_email_updates_enable_sign_in(self):
        self.role('owner')
        for role, endpoint in [('manager', 'managers'), ('cook', 'cooks'), ('resident', 'residents')]:
            member = self.users[role]
            old_email = member.email
            new_email = f'new-{role}@example.test'
            response = self.client.patch(f'/api/v1/{endpoint}/{member.pk}/', {'email': new_email}, format='json')
            self.assertEqual(response.status_code, 200, response.content)
            member.refresh_from_db()
            self.assertEqual(member.email, new_email)
            self.assertEqual(member.username, new_email)
            self.assertIsNotNone(authenticate(username=new_email, password='StrongPass2026!'))
            self.assertIsNone(authenticate(username=old_email, password='StrongPass2026!'))
        duplicate = self.client.patch(f'/api/v1/cooks/{self.users["cook"].pk}/',
                                      {'email': self.users['owner'].email}, format='json')
        self.assertEqual(duplicate.status_code, 400)
        self.role('manager')
        self.assertEqual(self.client.patch(f'/api/v1/managers/{self.users["manager"].pk}/',
                                           {'email': 'other@example.test'}, format='json').status_code, 403)
