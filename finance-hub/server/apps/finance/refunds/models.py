from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, MoneyField

from .enums import RefundStatus


class RefundRequest(BaseModel):
    reference = models.CharField(max_length=40, unique=True)
    order = models.ForeignKey("orders.OrderSnapshot", on_delete=models.PROTECT, related_name="refunds")
    amount = MoneyField()
    reason = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=as_choices(RefundStatus), default=RefundStatus.DRAFT.value)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    approval = models.ForeignKey("approvals.ApprovalRequest", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
