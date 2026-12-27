import logging
import time
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from django.utils import timezone
from management.services import send_rent_reminders

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Run the daily rent reminder scheduler. Use a process supervisor in production.'

    def handle(self, *args, **options):
        last_run = None
        self.stdout.write('Rent scheduler started.')
        while True:
            today = timezone.localdate()
            if today != last_run:
                try:
                    close_old_connections()
                    count = send_rent_reminders(today=today)
                    self.stdout.write(f'{today}: created {count} reminders.')
                    last_run = today
                except Exception:
                    logger.exception('Rent reminder run failed. Retrying in one minute.')
            time.sleep(60)
