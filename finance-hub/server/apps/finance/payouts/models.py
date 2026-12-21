from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, MoneyField

from .enums import BatchStatus, LineStatus


class PayoutBatch(BaseModel):
    reference = models.CharField(max_length=40, unique=True)
    period_start = models.DateField()
    period_end = models.DateField()
    status = models.CharField(max_length=10, choices=as_choices(BatchStatus), default=BatchStatus.DRAFT.value)
    prepared_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    approval = models.ForeignKey("approvals.ApprovalRequest", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    released_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    released_at = models.DateTimeField(null=True, blank=True)


class PayoutLine(BaseModel):
    batch = models.ForeignKey(PayoutBatch, on_delete=models.CASCADE, related_name="lines")
    partner = models.ForeignKey("partners.Partner", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    payee_user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")  # sales reps
    orders = models.ManyToManyField("orders.OrderSnapshot", blank=True, related_name="+")    # which orders this line pays
    gross = MoneyField()
    deductions = MoneyField(default=0)
    net = MoneyField()
    status = models.CharField(max_length=10, choices=as_choices(LineStatus), default=LineStatus.READY.value)
    hold_reason = models.CharField(max_length=120, blank=True)
