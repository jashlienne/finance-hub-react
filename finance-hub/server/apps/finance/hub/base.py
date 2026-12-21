from apps.platform.core.enums import Module
from apps.platform.core.services import BaseService


class FinanceService(BaseService):
    """Every finance service extends this, so the module is set in exactly one place."""

    module = Module.FINANCE
