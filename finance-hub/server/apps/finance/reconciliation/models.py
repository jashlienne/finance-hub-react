from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, MoneyField

from .enums import Provider, ReconStatus


class StatementImport(BaseModel):
    """One uploaded statement file. The same file cannot be imported twice."""

    provider = models.CharField(max_length=12, choices=as_choices(Provider))
    file_name = models.CharField(max_length=200, blank=True)
    file_sha256 = models.CharField(max_length=64)
    row_count = models.PositiveIntegerField()
    imported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["provider", "file_sha256"], name="uniq_statement_file")]


class StatementEntry(BaseModel):
    """One statement row after matching. 'Archived' hides it from the active queue; nothing is ever deleted."""

    statement = models.ForeignKey(StatementImport, on_delete=models.PROTECT, related_name="entries")
    provider = models.CharField(max_length=12, choices=as_choices(Provider), db_index=True)
    external_id = models.CharField(max_length=80)
    order_ref = models.CharField(max_length=60, db_index=True)
    order = models.ForeignKey("orders.OrderSnapshot", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    occurred_on = models.CharField(max_length=30, blank=True)
    amount = MoneyField()
    fee = MoneyField(null=True, blank=True)
    base_amount = MoneyField(default=0)
    surcharge = MoneyField(default=0)
    expected_amount = MoneyField(null=True, blank=True)
    variance = MoneyField(null=True, blank=True)
    delivery_margin = MoneyField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=as_choices(ReconStatus), db_index=True)
    strategy = models.CharField(max_length=30, blank=True)
    confidence = models.FloatField(default=0)
    details = models.JSONField(default=dict, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["created_at", "external_id"]
