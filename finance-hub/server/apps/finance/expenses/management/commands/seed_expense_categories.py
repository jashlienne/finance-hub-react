from django.core.management.base import BaseCommand

from apps.finance.expenses.seeding import seed_default_categories


class Command(BaseCommand):
    help = "Load the default expense categories. Safe to run more than once; existing categories are not changed."

    def handle(self, *args, **options):
        result = seed_default_categories()
        self.stdout.write(self.style.SUCCESS(f"Categories created: {result['created']}, already there: {result['existing']}"))
