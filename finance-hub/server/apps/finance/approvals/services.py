from django.db import transaction
from django.utils import timezone

from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService

from .domain import assert_maker_checker, ensure_pending
from .enums import ApprovalStatus
from .handlers import dispatch_outcome
from .models import ApprovalRequest


class ApprovalService(FinanceService):
    def submit(self, *, kind, target, amount, note=""):
        self._require(Capability.SUBMIT_FOR_APPROVAL)
        with transaction.atomic():
            req = ApprovalRequest.objects.create(
                kind=kind, target_type=target.__class__.__name__, target_id=target.pk,
                amount=amount, note=note, requested_by=self._actor,
            )
            self._audit("approval.submit", target=req, metadata={"kind": str(kind)})
        return req

    def decide(self, request_id, *, decision, note=""):
        """decision: ApprovalStatus.APPROVED | REJECTED | RETURNED"""
        self._require(Capability.APPROVE)
        with transaction.atomic():
            req = ApprovalRequest.objects.select_for_update().get(pk=request_id)
            ensure_pending(req.status)
            assert_maker_checker(req.requested_by_id, self._actor.pk)
            req.status = ApprovalStatus(decision).value
            req.decided_by = self._actor
            req.decided_at = timezone.now()
            req.decision_note = note
            req.save()
            dispatch_outcome(req)
            self._audit("approval.decide", target=req, metadata={"decision": str(decision)})
        return req
