from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.platform.core.enums import as_choices
from apps.platform.core.models import AppendOnlyModel, BaseModel, MoneyField

from .enums import AccountType, EntrySide, PeriodStatus


class Account(BaseModel):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    account_type = models.CharField(max_length=12, choices=as_choices(AccountType))
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} {self.name}"

    @property
    def normal_side(self) -> str:
        debit_types = (AccountType.ASSET.value, AccountType.EXPENSE.value)
        return EntrySide.DEBIT.value if self.account_type in debit_types else EntrySide.CREDIT.value


class Period(BaseModel):
    year = models.PositiveSmallIntegerField()
    month = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=10, choices=as_choices(PeriodStatus), default=PeriodStatus.OPEN.value)
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-year", "-month"]
        constraints = [models.UniqueConstraint(fields=["year", "month"], name="uniq_period_year_month")]

    @property
    def is_open(self) -> bool:
        return self.status == PeriodStatus.OPEN.value


class JournalEntry(AppendOnlyModel):
    reference = models.CharField(max_length=40, unique=True)
    entry_date = models.DateField()
    description = models.CharField(max_length=255)
    period = models.ForeignKey(Period, on_delete=models.PROTECT, related_name="entries")
    source_type = models.CharField(max_length=40, blank=True)   # order, refund, payout, commission, adjustment
    source_id = models.UUIDField(null=True, blank=True)
    posted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    reverses = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="reversals")

    class Meta:
        ordering = ["-entry_date", "-created_at"]
        indexes = [models.Index(fields=["source_type", "source_id"])]


class JournalLine(AppendOnlyModel):
    entry = models.ForeignKey(JournalEntry, on_delete=models.PROTECT, related_name="lines")
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="lines")
    side = models.CharField(max_length=6, choices=as_choices(EntrySide))
    amount = MoneyField()
    memo = models.CharField(max_length=255, blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name="journalline_amount_positive")]
