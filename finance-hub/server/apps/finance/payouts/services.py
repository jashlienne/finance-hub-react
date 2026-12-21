from django.db import transaction
from django.utils import timezone

from apps.finance.approvals.enums import ApprovalKind, ApprovalStatus
from apps.finance.approvals.handlers import register_outcome_handler
from apps.finance.approvals.services import ApprovalService
from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService
from apps.finance.orders.enums import PayoutStatus
from apps.finance.orders.models import OrderSnapshot
from apps.finance.partners.models import PartnerBankAccount
from apps.platform.core.exceptions import InvalidStateError, ValidationDomainError

from .domain import PayableOrder, hold_reason, summarize_partner_payables
from .enums import BatchStatus, LineStatus
from .models import PayoutBatch, PayoutLine


def _bank_state():
    now = timezone.now()
    state = {}
    for acct in PartnerBankAccount.objects.filter(is_current=True, is_verified=True):
        state[str(acct.partner_id)] = (True, bool(acct.hold_until and acct.hold_until > now))
    return state


def _unpaid_orders():
    return OrderSnapshot.objects.filter(lifecycle__payout_status=PayoutStatus.UNPAID.value).select_related("partner", "lifecycle")


class PayoutService(FinanceService):
    def partner_payables(self):
        """The 'Partner payouts' page: what we owe each partner for unpaid orders."""
        self._require(Capability.VIEW_TRANSACTIONS)
        orders = [PayableOrder(o.order_ref, str(o.partner_id), o.partner.display_name, o.partner_share) for o in _unpaid_orders()]
        return summarize_partner_payables(orders, _bank_state())

    def create_batch_from_unpaid(self):
        self._require(Capability.PREPARE_PAYOUT)
        snaps = list(_unpaid_orders())
        if not snaps:
            raise ValidationDomainError("There are no unpaid orders to pay.")
        bank = _bank_state()
        by_partner = {}
        for o in snaps:
            by_partner.setdefault(o.partner_id, []).append(o)
        today = timezone.localdate()
        with transaction.atomic():
            batch = PayoutBatch.objects.create(
                reference=f"PAY-{today:%Y%m%d}-{PayoutBatch.objects.filter(created_at__date=today).count() + 1}",
                period_start=min(o.ordered_at for o in snaps).date(), period_end=max(o.ordered_at for o in snaps).date(),
                prepared_by=self._actor,
            )
            for partner_id, orders in by_partner.items():
                net = sum(o.partner_share for o in orders)
                verified, on_hold = bank.get(str(partner_id), (False, False))
                reason = hold_reason(net=net, bank_verified=verified, bank_on_hold=on_hold)
                line = PayoutLine.objects.create(
                    batch=batch, partner_id=partner_id, gross=net, net=net,
                    status=LineStatus.HELD.value if reason else LineStatus.READY.value, hold_reason=reason or "",
                )
                line.orders.set(orders)
            self._audit("payout.batch_created", target=batch, metadata={"partners": len(by_partner)})
        return batch

    def submit_for_approval(self, batch: PayoutBatch):
        self._require(Capability.PREPARE_PAYOUT)
        if batch.status != BatchStatus.DRAFT.value:
            raise InvalidStateError("Only draft batches can be submitted.")
        total = sum(l.net for l in batch.lines.filter(status=LineStatus.READY.value))
        with transaction.atomic():
            batch.approval = ApprovalService(self._actor, self._policy).submit(
                kind=ApprovalKind.PAYOUT_BATCH, target=batch, amount=total)
            batch.status = BatchStatus.SUBMITTED.value
            batch.save()
            self._audit("payout.submit", target=batch)
        return batch

    def release(self, batch: PayoutBatch):
        """Boss only. Needs an approved request. Held lines stay out and roll into the next batch."""
        self._require(Capability.RELEASE_PAYOUT)
        with transaction.atomic():
            batch = PayoutBatch.objects.select_for_update().get(pk=batch.pk)
            if batch.status == BatchStatus.RELEASED.value:
                raise InvalidStateError("Batch already released.")
            if batch.approval is None or batch.approval.status != ApprovalStatus.APPROVED.value:
                raise InvalidStateError("Batch is not approved.")
            for line in batch.lines.filter(status=LineStatus.READY.value):
                line.status = LineStatus.PAID.value
                line.save(update_fields=["status", "updated_at"])
                for order in line.orders.all():
                    life = order.lifecycle
                    life.payout_status = PayoutStatus.PAID.value
                    life.save(update_fields=["payout_status", "updated_at"])
            batch.status = BatchStatus.RELEASED.value
            batch.released_by = self._actor
            batch.released_at = timezone.now()
            batch.save()
            self._audit("payout.release", target=batch)
        return batch


def _on_payout_decided(request):
    status = BatchStatus.APPROVED if request.status == ApprovalStatus.APPROVED.value else BatchStatus.REJECTED
    PayoutBatch.objects.filter(approval=request).update(status=status.value)


register_outcome_handler(ApprovalKind.PAYOUT_BATCH, _on_payout_decided)
