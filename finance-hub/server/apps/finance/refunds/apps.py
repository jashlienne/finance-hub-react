from django.apps import AppConfig


class RefundsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.finance.refunds"

    def ready(self):
        from . import services  # noqa: F401  (registers the approval outcome handler)
