from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, MoneyField

from .enums import CostType, Department, ExpenseStatus


class CostCategory(BaseModel):
    """
    The expense category list. Two levels: a category (parent is empty) and its subcategories.
    Boss-managed. A code never changes and is never deleted (old expenses use it): switch it off instead.
    """

    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=120)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children")
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "code"]
        verbose_name_plural = "cost categories"

    def __str__(self):
        return self.code


class Vendor(BaseModel):
    """Who we pay. Bank details are deliberately not stored here yet: payments are made outside the system."""

    name = models.CharField(max_length=200, unique=True)
    is_individual = models.BooleanField(default=False)      # a person (landlord, contractor): personal data, handle with care
    default_subcategory = models.ForeignKey(CostCategory, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    notes = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Expense(BaseModel):
    """Operating cost. Never deleted: a mistake is VOIDED with a reason (the audit trail keeps it)."""

    expense_date = models.DateField(db_index=True)
    category = models.CharField(max_length=40, db_index=True)        # code of a top-level CostCategory
    subcategory = models.CharField(max_length=40, db_index=True)     # code of one of its children
    title = models.CharField(max_length=200)
    amount = MoneyField()
    payment_method = models.CharField(max_length=60, default="Corporate Bank")
    is_recurring = models.BooleanField(default=False)
    cost_type = models.CharField(max_length=10, choices=as_choices(CostType), default=CostType.ONE_OFF.value)
    vendor = models.ForeignKey(Vendor, null=True, blank=True, on_delete=models.PROTECT, related_name="expenses")
    department = models.CharField(max_length=20, choices=as_choices(Department), blank=True)
    service_start = models.DateField(null=True, blank=True)          # months a bill covers, e.g. water June to September
    service_end = models.DateField(null=True, blank=True)
    invoice_number = models.CharField(max_length=60, blank=True)
    tax_amount = MoneyField(default=0)                               # SST included in the amount
    status = models.CharField(max_length=20, choices=as_choices(ExpenseStatus), default=ExpenseStatus.WAITING_APPROVAL.value)
    receipt_key = models.CharField(max_length=255, blank=True)      # S3 object key
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    approval = models.ForeignKey("approvals.ApprovalRequest", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    voided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    void_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-expense_date", "-created_at"]
