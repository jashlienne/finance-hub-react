"""One place that turns business-rule errors into HTTP responses (all modules share it)."""
from rest_framework.response import Response
from rest_framework.views import exception_handler

from apps.platform.core import exceptions as ex

STATUS_BY_ERROR = (
    (ex.PermissionDeniedError, 403),
    (ex.MakerCheckerViolation, 403),
    (ex.NotFoundError, 404),
    (ex.ValidationDomainError, 400),
    (ex.InvalidStateError, 409),
    (ex.PeriodClosedError, 409),
    (ex.ImmutableRecordError, 409),
)


def domain_exception_handler(exc, context):
    if isinstance(exc, ex.DomainError):
        for error_type, status in STATUS_BY_ERROR:
            if isinstance(exc, error_type):
                return Response({"code": exc.code, "detail": str(exc)}, status=status)
        return Response({"code": exc.code, "detail": str(exc)}, status=400)
    return exception_handler(exc, context)
