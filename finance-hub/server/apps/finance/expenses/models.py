from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, MoneyField

from .enums import ExpenseCategory, ExpenseStatus


class Expense(BaseModel):
    """Operating cost. Never deleted: a mistake is VOIDED with a reason (the audit trail keeps it)."""

    expense_date = models.DateField(db_index=True)
    category = models.CharField(max_length=24, choices=as_choices(ExpenseCategory))
    title = models.CharField(max_length=200)
    amount = MoneyField()
    payment_method = models.CharField(max_length=60, default="Corporate Bank")
    is_recurring = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=as_choices(ExpenseStatus), default=ExpenseStatus.WAITING_APPROVAL.value)
    receipt_key = models.CharField(max_length=255, blank=True)      # S3 object key
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    approval = models.ForeignKey("approvals.ApprovalRequest", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    voided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    void_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-expense_date", "-created_at"]
