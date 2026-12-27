from getpass import getpass
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import transaction
from management.models import Property, User


class Command(BaseCommand):
    help = 'Create a property and its first owner account.'

    @transaction.atomic
    def handle(self, *args, **options):
        name = input('Property name: ').strip()
        email = input('Owner email: ').strip().lower()
        full_name = input('Owner name: ').strip().split(maxsplit=1)
        password = getpass('Owner password: ')
        if password != getpass('Confirm password: '):
            raise CommandError('Passwords do not match.')
        try:
            validate_email(email)
            validate_password(password)
        except ValidationError as exc:
            raise CommandError(' '.join(exc.messages))
        if not name or len(name) > 120 or not full_name or User.objects.filter(email__iexact=email).exists():
            raise CommandError('Provide a property name, owner name and unused email address.')
        property = Property.objects.create(name=name)
        User.objects.create_user(username=email, email=email, password=password, role=User.Role.OWNER,
            property=property, first_name=full_name[0], last_name=full_name[1] if len(full_name) > 1 else '')
        self.stdout.write(self.style.SUCCESS('Property and owner created.'))
