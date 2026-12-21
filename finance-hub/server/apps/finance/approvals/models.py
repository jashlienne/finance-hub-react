from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, MoneyField

from .enums import ApprovalKind, ApprovalStatus


class ApprovalRequest(BaseModel):
    kind = models.CharField(max_length=20, choices=as_choices(ApprovalKind))
    target_type = models.CharField(max_length=80)
    target_id = models.UUIDField()
    amount = MoneyField(default=0)
    note = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=as_choices(ApprovalStatus), default=ApprovalStatus.PENDING.value)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    decided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    decided_at = models.DateTimeField(null=True, blank=True)
    decision_note = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=["status", "kind"]), models.Index(fields=["target_type", "target_id"])]
