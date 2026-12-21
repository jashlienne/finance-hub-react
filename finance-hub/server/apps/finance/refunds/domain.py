from decimal import Decimal

from apps.platform.core.exceptions import ValidationDomainError


def validate_refund_amount(payment_amount: Decimal, already_refunded: Decimal, requested: Decimal):
    if requested <= 0:
        raise ValidationDomainError("Refund must be more than zero.")
    if already_refunded + requested > payment_amount:
        raise ValidationDomainError("Refund is more than the amount paid.")
