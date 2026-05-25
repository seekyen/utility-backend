from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Truncate all billing-related tables'

    def handle(self, *args, **kwargs):
        tables = [
            'advance_payment',
            'payment',
            'water_bill_charge',
            'water_bill',
            'billing_period',
        ]
        with connection.cursor() as cursor:
            for table in tables:
                cursor.execute(f'DELETE FROM {table}')
                self.stdout.write(f'Truncated: {table}')

        self.stdout.write(self.style.SUCCESS('All billing tables cleared.'))
