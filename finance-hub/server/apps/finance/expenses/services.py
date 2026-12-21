from django.db import transaction

from apps.finance.approvals.enums import ApprovalKind, ApprovalStatus
from apps.finance.approvals.handlers import register_outcome_handler
from apps.finance.approvals.services import ApprovalService
from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService
from apps.platform.core.exceptions import InvalidStateError, ValidationDomainError

from .enums import ExpenseStatus
from .models import Expense


class ExpenseService(FinanceService):
    def record(self, *, expense_date, category, title, amount, payment_method="Corporate Bank", is_recurring=False):
        """The boss records an approved expense directly. Finance staff prepare it; the boss approves (maker-checker)."""
        self._require(Capability.RECORD_EXPENSE)
        direct = self._can(Capability.APPROVE)
        with transaction.atomic():
            expense = Expense.objects.create(
                expense_date=expense_date, category=category, title=title, amount=amount,
                payment_method=payment_method, is_recurring=is_recurring, created_by=self._actor,
                status=ExpenseStatus.APPROVED.value if direct else ExpenseStatus.WAITING_APPROVAL.value,
            )
            if not direct:
                expense.approval = ApprovalService(self._actor, self._policy).submit(
                    kind=ApprovalKind.EXPENSE, target=expense, amount=amount, note=title
                )
                expense.save(update_fields=["approval", "updated_at"])
            self._audit("expense.recorded", target=expense, metadata={"direct": direct})
        return expense

    def void(self, expense_id, *, reason):
        self._require(Capability.VOID_EXPENSE)
        if not reason.strip():
            raise ValidationDomainError("A reason is required to void an expense.")
        with transaction.atomic():
            expense = Expense.objects.select_for_update().get(pk=expense_id)
            if expense.status == ExpenseStatus.VOIDED.value:
                raise InvalidStateError("Already voided.")
            expense.status = ExpenseStatus.VOIDED.value
            expense.voided_by = self._actor
            expense.void_reason = reason
            expense.save()
            self._audit("expense.voided", target=expense, metadata={"reason": reason})
        return expense


def _on_expense_decided(request):
    status = ExpenseStatus.APPROVED if request.status == ApprovalStatus.APPROVED.value else ExpenseStatus.VOIDED
    Expense.objects.filter(approval=request).update(status=status.value)


register_outcome_handler(ApprovalKind.EXPENSE, _on_expense_decided)
