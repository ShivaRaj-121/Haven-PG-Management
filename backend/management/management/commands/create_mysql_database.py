import re
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Create the configured MySQL database if it does not exist.'

    def handle(self, *args, **options):
        config = settings.DATABASES['default']
        if config['ENGINE'] != 'django.db.backends.mysql':
            raise CommandError('Set DB_ENGINE=mysql first.')
        name = config['NAME']
        if not re.fullmatch(r'[A-Za-z0-9_]+', name):
            raise CommandError('Database name must contain only letters, numbers and underscores.')
        import MySQLdb
        try:
            connection = MySQLdb.connect(host=config['HOST'], port=int(config['PORT']), user=config['USER'],
                                         passwd=config['PASSWORD'], charset='utf8mb4')
            try:
                with connection.cursor() as cursor:
                    cursor.execute(f'CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
            finally:
                connection.close()
        except MySQLdb.Error as exc:
            raise CommandError(f'MySQL database creation failed (error {exc.args[0]}). Check the connection and CREATE permission.')
        self.stdout.write(self.style.SUCCESS('MySQL database is ready.'))
