from django.apps import AppConfig


class HubConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.finance.hub"

    def ready(self):
        from apps.platform.core.enums import Module
        from apps.platform.core.policies import register_module_capabilities

        from .access import FINANCE_ROLE_CAPABILITIES

        register_module_capabilities(Module.FINANCE, FINANCE_ROLE_CAPABILITIES)
