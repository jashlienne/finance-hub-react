"""
Database tests (need PostgreSQL, or SQLite for a quick check). Run with:   pytest apps/finance/expenses/tests/dbtest_services.py
They are not picked up by run_pure_tests.py, which stays database-free.
"""
from datetime import date
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.finance.approvals.enums import ApprovalStatus
from apps.finance.approvals.services import ApprovalService
from apps.finance.expenses.enums import ExpenseStatus
from apps.finance.expenses.models import CostCategory
from apps.finance.expenses.seeding import seed_default_categories
from apps.finance.expenses.services import ExpenseService
from apps.platform.accounts.models import ModuleRole
from apps.platform.core.enums import Role
from apps.platform.core.exceptions import PermissionDeniedError, ValidationDomainError

pytestmark = pytest.mark.django_db
User = get_user_model()


def make_user(email, role=None, boss=False):
    user = User.objects.create_user(email, "pw-12345-test", is_superuser=boss)
    if role:
        ModuleRole.objects.create(user=user, module="finance", role=role.value)
    return user


@pytest.fixture
def boss():
    return make_user("boss@example.com", boss=True)


@pytest.fixture
def staff():
    return make_user("finance@example.com", Role.FINANCE_STAFF)


@pytest.fixture(autouse=True)
def categories():
    seed_default_categories()


def water_bill(**extra):
    base = dict(expense_date=date(2026, 10, 2), category="PREMISES", subcategory="WATER", title="Office water billing",
                amount=Decimal("200.00"), cost_type="VARIABLE", service_start=date(2026, 6, 1), service_end=date(2026, 9, 30))
    return {**base, **extra}


def test_seed_is_safe_to_repeat_and_keeps_boss_changes(boss):
    assert CostCategory.objects.count() == 36
    ExpenseService(boss).rename_category("PREMISES", name="Office premises")
    assert seed_default_categories() == {"created": 0, "existing": 36}
    assert CostCategory.objects.get(code="PREMISES").name == "Office premises"


def test_finance_staff_expense_waits_for_the_boss_and_counts_only_once_approved(boss, staff):
    expense = ExpenseService(staff).record(**water_bill())
    assert expense.status == ExpenseStatus.WAITING_APPROVAL.value and expense.approval_id
    assert ExpenseService(boss).monthly_costs() == []
    ApprovalService(boss).decide(expense.approval_id, decision=ApprovalStatus.APPROVED)
    expense.refresh_from_db()
    assert expense.status == ExpenseStatus.APPROVED.value
    rows = ExpenseService(boss).monthly_costs()
    assert [(r["month"], r["total"]) for r in rows] == [(6, Decimal("50.00")), (7, Decimal("50.00")), (8, Decimal("50.00")), (9, Decimal("50.00"))]


def test_boss_expense_is_approved_at_once_and_bad_input_is_refused(boss):
    assert ExpenseService(boss).record(**water_bill()).status == ExpenseStatus.APPROVED.value
    for bad in (dict(subcategory="CLOUD_HOSTING"), dict(category="NOPE"), dict(service_end=None),
                dict(cost_type="ONE_OFF", is_recurring=True), dict(tax_amount=Decimal("999.00")), dict(department="CIRCUS")):
        with pytest.raises(ValidationDomainError):
            ExpenseService(boss).record(**water_bill(**bad))


def test_nothing_can_be_recorded_before_the_categories_are_loaded(boss):
    CostCategory.objects.filter(parent__isnull=False).delete()
    CostCategory.objects.all().delete()
    with pytest.raises(ValidationDomainError, match="seed_expense_categories"):
        ExpenseService(boss).record(**water_bill())


def test_only_the_boss_changes_the_category_list(boss, staff):
    with pytest.raises(PermissionDeniedError):
        ExpenseService(staff).add_category(code="TRAVEL_ABROAD", name="Travel abroad", parent_code="PEOPLE")
    ExpenseService(boss).add_category(code="TRAVEL_ABROAD", name="Travel abroad", parent_code="PEOPLE")
    with pytest.raises(ValidationDomainError):
        ExpenseService(boss).add_category(code="TOO_DEEP", name="Too deep", parent_code="TRAVEL_ABROAD")
    ExpenseService(boss).set_category_active("PEOPLE", active=False)
    assert not CostCategory.objects.get(code="TRAVEL_ABROAD").is_active
    with pytest.raises(ValidationDomainError):
        ExpenseService(boss).record(**water_bill(category="PEOPLE", subcategory="TRAVEL_ABROAD"))


def test_vendors_are_unique_by_name_and_usable_on_an_expense(boss, staff):
    vendor = ExpenseService(staff).create_vendor(name="TT dotCom Sdn Bhd", default_subcategory="INTERNET_TELECOM")
    with pytest.raises(ValidationDomainError):
        ExpenseService(staff).create_vendor(name="tt dotcom sdn bhd")
    expense = ExpenseService(boss).record(**water_bill(category="TECHNOLOGY", subcategory="INTERNET_TELECOM", vendor_id=vendor.pk,
                                                       service_start=None, service_end=None))
    assert expense.vendor_id == vendor.pk


def test_api_lists_categories_and_records_an_expense(boss):
    client = APIClient()
    client.force_login(boss)
    tree = client.get("/api/v1/finance/expenses/categories/").json()["results"]
    assert tree[0]["code"] == "PREMISES" and tree[0]["children"][0]["code"] == "RENT"
    response = client.post("/api/v1/finance/expenses/", {**{k: str(v) for k, v in water_bill().items()}}, format="json")
    assert response.status_code == 201, response.content
    assert response.json()["subcategory"] == "WATER"
    bad = client.post("/api/v1/finance/expenses/", {**{k: str(v) for k, v in water_bill(subcategory="CLOUD_HOSTING").items()}}, format="json")
    assert bad.status_code == 400
    listing = client.get("/api/v1/finance/expenses/").json()
    assert listing["summary"]["by_category"][0]["category"] == "PREMISES"
