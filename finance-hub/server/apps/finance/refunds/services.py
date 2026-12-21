from decimal import Decimal

from django.db import transaction
from django.db.models import Sum

from apps.finance.approvals.enums import ApprovalKind, ApprovalStatus
from apps.finance.approvals.handlers import register_outcome_handler
from apps.finance.approvals.services import ApprovalService
from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService

from .domain import validate_refund_amount
from .enums import RefundStatus
from .models import RefundRequest


class RefundService(FinanceService):
    def prepare_and_submit(self, *, reference, order, amount, reason):
        self._require(Capability.PREPARE_REFUND)
        already = order.refunds.exclude(status=RefundStatus.REJECTED.value).aggregate(t=Sum("amount"))["t"] or Decimal("0")
        validate_refund_amount(order.total_amount, already, amount)
        with transaction.atomic():
            refund = RefundRequest.objects.create(
                reference=reference, order=order, amount=amount, reason=reason, requested_by=self._actor,
                status=RefundStatus.WAITING_APPROVAL.value,
            )
            refund.approval = ApprovalService(self._actor, self._policy).submit(
                kind=ApprovalKind.REFUND, target=refund, amount=amount, note=reason
            )
            refund.save(update_fields=["approval", "updated_at"])
            self._audit("refund.submit", target=refund)
        return refund


def _on_refund_decided(request):
    approved = request.status == ApprovalStatus.APPROVED.value
    RefundRequest.objects.filter(approval=request).update(
        status=RefundStatus.APPROVED.value if approved else RefundStatus.REJECTED.value
    )


register_outcome_handler(ApprovalKind.REFUND, _on_refund_decided)
