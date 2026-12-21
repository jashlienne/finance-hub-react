from apps.platform.core.exceptions import PermissionDeniedError
from apps.platform.core.policies import Policy, policy_for


class BaseService:
    """
    Base for every business service in every module.

    - Subclass once per module and set `module` (see apps.finance.hub.base.FinanceService).
    - `_actor` and `_policy` are private: callers use verbs, not internals.
    - `_require()` checks permission and writes a "blocked" audit row when denied.
    - Call `_require()` BEFORE opening `transaction.atomic()`, otherwise the
      blocked-attempt audit row would be rolled back with the transaction.
    """

    module = None

    def __init__(self, actor, policy: Policy = None):
        self._actor = actor
        self._policy = policy or policy_for(actor, self.module)

    @property
    def actor(self):
        return self._actor

    def _can(self, capability) -> bool:
        return self._policy.can(capability)

    def _require(self, capability) -> None:
        try:
            self._policy.require(capability)
        except PermissionDeniedError:
            self._audit("permission_denied", metadata={"capability": str(capability)}, outcome="blocked")
            raise

    def _audit(self, action, target=None, metadata=None, outcome="success") -> None:
        # Imported here to avoid a circular import between core and audit.
        from apps.platform.audit.services import AuditService

        merged = {"module": str(self.module) if self.module else "", **(metadata or {})}
        AuditService().record(actor=self._actor, action=action, target=target, metadata=merged, outcome=outcome)
