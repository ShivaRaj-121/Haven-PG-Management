from django.core.management.base import BaseCommand
from management.services import send_rent_reminders


class Command(BaseCommand):
    help = 'Generate monthly rent charges and send deduplicated in-app reminders during days 1–7.'

    def handle(self, *args, **options):
        count = send_rent_reminders()
        self.stdout.write(self.style.SUCCESS(f'Created {count} rent reminders.'))
