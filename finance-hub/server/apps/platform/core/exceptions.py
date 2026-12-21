class DomainError(Exception):
    """Base for every business-rule error. API layer turns these into 4xx responses."""
    code = "domain_error"

    def __init__(self, message=""):
        super().__init__(message or self.__class__.__name__)


class PermissionDeniedError(DomainError):
    code = "permission_denied"


class NotFoundError(DomainError):
    code = "not_found"


class ValidationDomainError(DomainError):
    code = "validation_error"


class ImmutableRecordError(DomainError):
    code = "immutable_record"


class UnbalancedEntryError(ValidationDomainError):
    code = "unbalanced_entry"


class PeriodClosedError(DomainError):
    code = "period_closed"


class MakerCheckerViolation(DomainError):
    code = "maker_checker_violation"


class InvalidStateError(DomainError):
    code = "invalid_state"
