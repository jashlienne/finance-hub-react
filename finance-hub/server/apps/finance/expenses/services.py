from decimal import Decimal

from django.db import transaction

from apps.finance.approvals.enums import ApprovalKind, ApprovalStatus
from apps.finance.approvals.handlers import register_outcome_handler
from apps.finance.approvals.services import ApprovalService
from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService
from apps.platform.core.exceptions import InvalidStateError, NotFoundError, ValidationDomainError

from .domain import (
    ExpenseFact, monthly_by_category, validate_cost_type, validate_new_code, validate_service_period, validate_tax,
)
from .enums import CostType, Department, ExpenseStatus
from .models import CostCategory, Expense, Vendor
from .repositories import CategoryRepository, ExpenseRepository


def expense_fact(e) -> ExpenseFact:
    return ExpenseFact(e.category, e.amount, e.is_recurring, subcategory=e.subcategory, cost_type=e.cost_type,
                       expense_date=e.expense_date, service_start=e.service_start, service_end=e.service_end)


class ExpenseService(FinanceService):
    def __init__(self, actor, policy=None, categories=None):
        super().__init__(actor, policy)
        self._categories = categories or CategoryRepository()

    # ---- expenses ----
    def record(self, *, expense_date, category, subcategory, title, amount, payment_method="Corporate Bank",
               is_recurring=False, cost_type=CostType.ONE_OFF.value, vendor_id=None, department="",
               service_start=None, service_end=None, invoice_number="", tax_amount=Decimal("0.00")):
        """The boss records an approved expense directly. Finance staff prepare it; the boss approves (maker-checker)."""
        self._require(Capability.RECORD_EXPENSE)
        catalog = self._categories.catalog()
        if not len(catalog):
            raise ValidationDomainError("Expense categories are not set up yet. Run: python manage.py seed_expense_categories")
        catalog.validate(category, subcategory)
        validate_cost_type(cost_type, is_recurring)
        validate_service_period(service_start, service_end)
        validate_tax(tax_amount, amount)
        if department and department not in {d.value for d in Department}:
            raise ValidationDomainError(f"'{department}' is not a department.")
        vendor = None
        if vendor_id:
            vendor = Vendor.objects.filter(pk=vendor_id, is_active=True).first()
            if vendor is None:
                raise NotFoundError("Vendor not found.")

        direct = self._can(Capability.APPROVE)
        with transaction.atomic():
            expense = Expense.objects.create(
                expense_date=expense_date, category=category, subcategory=subcategory, title=title, amount=amount,
                payment_method=payment_method, is_recurring=is_recurring, cost_type=cost_type, vendor=vendor,
                department=department, service_start=service_start, service_end=service_end,
                invoice_number=invoice_number, tax_amount=tax_amount, created_by=self._actor,
                status=ExpenseStatus.APPROVED.value if direct else ExpenseStatus.WAITING_APPROVAL.value,
            )
            if not direct:
                expense.approval = ApprovalService(self._actor, self._policy).submit(
                    kind=ApprovalKind.EXPENSE, target=expense, amount=amount, note=title
                )
                expense.save(update_fields=["approval", "updated_at"])
            self._audit("expense.recorded", target=expense, metadata={"direct": direct, "subcategory": subcategory})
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

    def monthly_costs(self, start=None, end=None):
        """Cost per month and category from approved expenses. A bill with a service period is spread over its months."""
        self._require(Capability.VIEW_TRANSACTIONS)
        facts = [expense_fact(e) for e in ExpenseRepository().approved()]
        rows = monthly_by_category(facts)
        if start:
            rows = [r for r in rows if (r["year"], r["month"]) >= (start.year, start.month)]
        if end:
            rows = [r for r in rows if (r["year"], r["month"]) <= (end.year, end.month)]
        return rows

    # ---- vendors ----
    def create_vendor(self, *, name, is_individual=False, default_subcategory=None, notes=""):
        self._require(Capability.RECORD_EXPENSE)
        name = (name or "").strip()
        if not name:
            raise ValidationDomainError("A vendor needs a name.")
        if Vendor.objects.filter(name__iexact=name).exists():
            raise ValidationDomainError(f"Vendor '{name}' already exists.")
        sub = None
        if default_subcategory:
            sub = CostCategory.objects.filter(code=default_subcategory, parent__isnull=False, is_active=True).first()
            if sub is None:
                raise ValidationDomainError(f"'{default_subcategory}' is not an active subcategory.")
        with transaction.atomic():
            vendor = Vendor.objects.create(name=name, is_individual=is_individual, default_subcategory=sub, notes=notes)
            self._audit("vendor.created", target=vendor)
        return vendor

    # ---- the category list (boss only: it is a setting) ----
    def categories(self, only_active=True):
        self._require(Capability.VIEW_TRANSACTIONS)
        return self._categories.tree(only_active=only_active)

    def add_category(self, *, code, name, parent_code=None):
        self._require(Capability.MANAGE_SETTINGS)
        if not (name or "").strip():
            raise ValidationDomainError("A category needs a name.")
        validate_new_code(code, parent_code, self._categories.catalog())
        parent = CostCategory.objects.get(code=parent_code) if parent_code else None
        siblings = CostCategory.objects.filter(parent=parent).count()
        with transaction.atomic():
            category = CostCategory.objects.create(code=code, name=name.strip(), parent=parent, sort_order=siblings + 1)
            self._audit("expense_category.added", target=category, metadata={"code": code, "parent": parent_code or ""})
        return category

    def rename_category(self, code, *, name):
        self._require(Capability.MANAGE_SETTINGS)
        if not (name or "").strip():
            raise ValidationDomainError("A category needs a name.")
        with transaction.atomic():
            category = self._get_category(code)
            old, category.name = category.name, name.strip()
            category.save(update_fields=["name", "updated_at"])
            self._audit("expense_category.renamed", target=category, metadata={"from": old, "to": category.name})
        return category

    def set_category_active(self, code, *, active):
        """Switch a category on or off. Switching a category off also switches off its subcategories. Nothing is deleted."""
        self._require(Capability.MANAGE_SETTINGS)
        with transaction.atomic():
            category = self._get_category(code)
            category.is_active = active
            category.save(update_fields=["is_active", "updated_at"])
            if not active:
                category.children.update(is_active=False)
            self._audit("expense_category.active_changed", target=category, metadata={"active": active})
        return category

    @staticmethod
    def _get_category(code):
        try:
            return CostCategory.objects.get(code=code)
        except CostCategory.DoesNotExist as exc:
            raise NotFoundError(f"Category '{code}' not found.") from exc


def _on_expense_decided(request):
    status = ExpenseStatus.APPROVED if request.status == ApprovalStatus.APPROVED.value else ExpenseStatus.VOIDED
    Expense.objects.filter(approval=request).update(status=status.value)


register_outcome_handler(ApprovalKind.EXPENSE, _on_expense_decided)
