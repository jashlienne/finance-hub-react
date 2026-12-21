from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, MoneyField

from .enums import StatementStatus


class CommissionPlan(BaseModel):
    """Boss only. Hidden from finance staff."""

    name = models.CharField(max_length=80)
    effective_from = models.DateField()
    is_active = models.BooleanField(default=True)


class CommissionTier(BaseModel):
    plan = models.ForeignKey(CommissionPlan, on_delete=models.CASCADE, related_name="tiers")
    min_attainment_pct = models.DecimalField(max_digits=6, decimal_places=2)
    rate_pct = models.DecimalField(max_digits=5, decimal_places=2)
    bonus = MoneyField(default=0)


class CommissionStatement(BaseModel):
    rep = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="commission_statements")
    plan = models.ForeignKey(CommissionPlan, on_delete=models.PROTECT, related_name="+")
    period_start = models.DateField()
    period_end = models.DateField()
    sales_total = MoneyField()
    target = MoneyField()
    clawbacks = MoneyField(default=0)
    commission_amount = MoneyField()
    status = models.CharField(max_length=20, choices=as_choices(StatementStatus), default=StatementStatus.DRAFT.value)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["rep", "period_start", "period_end"], name="uniq_statement_rep_period")]
