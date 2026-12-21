from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.finance.expenses"

    def ready(self):
        from . import services  # noqa: F401  (registers the approval outcome handler)
