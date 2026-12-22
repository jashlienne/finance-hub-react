from decimal import Decimal

from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.expenses.domain import expense_summary
from apps.finance.expenses.enums import CostType, Department
from apps.finance.expenses.models import Expense, Vendor
from apps.finance.expenses.repositories import ExpenseRepository
from apps.finance.expenses.services import ExpenseService, expense_fact
from apps.finance.hub.access import Capability
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module

FINANCE = Module.FINANCE


def expense_row(e) -> dict:
    return {
        "id": str(e.pk), "expense_date": e.expense_date.isoformat(), "category": e.category, "subcategory": e.subcategory,
        "title": e.title, "amount": e.amount, "payment_method": e.payment_method, "is_recurring": e.is_recurring,
        "cost_type": e.cost_type, "vendor": e.vendor.name if e.vendor_id else "", "department": e.department,
        "service_start": e.service_start.isoformat() if e.service_start else None,
        "service_end": e.service_end.isoformat() if e.service_end else None,
        "invoice_number": e.invoice_number, "tax_amount": e.tax_amount, "status": e.status,
    }


class ExpenseInputSerializer(serializers.Serializer):
    expense_date = serializers.DateField()
    category = serializers.CharField(max_length=40)
    subcategory = serializers.CharField(max_length=40)
    title = serializers.CharField(max_length=200)
    amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.01"))
    payment_method = serializers.CharField(max_length=60, required=False)
    is_recurring = serializers.BooleanField(required=False)
    cost_type = serializers.ChoiceField(choices=[c.value for c in CostType], required=False)
    vendor_id = serializers.UUIDField(required=False, allow_null=True)
    department = serializers.ChoiceField(choices=[d.value for d in Department], required=False, allow_blank=True)
    service_start = serializers.DateField(required=False, allow_null=True)
    service_end = serializers.DateField(required=False, allow_null=True)
    invoice_number = serializers.CharField(max_length=60, required=False, allow_blank=True)
    tax_amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.00"), required=False)


class VendorInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    is_individual = serializers.BooleanField(required=False)
    default_subcategory = serializers.CharField(max_length=40, required=False, allow_null=True, allow_blank=True)
    notes = serializers.CharField(max_length=255, required=False, allow_blank=True)


class ExpenseListCreateView(APIView):
    def get_permissions(self):
        cap = Capability.RECORD_EXPENSE if self.request.method == "POST" else Capability.VIEW_TRANSACTIONS
        return [require_capability(cap, FINANCE)()]

    def get(self, request):
        facts = [expense_fact(e) for e in ExpenseRepository().approved()]
        rows = Expense.objects.select_related("vendor")[:500]
        return Response({"summary": expense_summary(facts), "results": [expense_row(e) for e in rows]})

    def post(self, request):
        data = ExpenseInputSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        expense = ExpenseService(request.user).record(**data.validated_data)
        return Response(expense_row(expense), status=201)


class ExpenseVoidView(APIView):
    permission_classes = [require_capability(Capability.VOID_EXPENSE, FINANCE)]

    def post(self, request, expense_id):
        expense = ExpenseService(request.user).void(expense_id, reason=str(request.data.get("reason", "")))
        return Response(expense_row(expense))


class ExpenseCategoriesView(APIView):
    permission_classes = [require_capability(Capability.VIEW_TRANSACTIONS, FINANCE)]

    def get(self, request):
        return Response({"results": ExpenseService(request.user).categories()})


class ExpenseMonthlyCostsView(APIView):
    permission_classes = [require_capability(Capability.VIEW_TRANSACTIONS, FINANCE)]

    def get(self, request):
        return Response({"results": ExpenseService(request.user).monthly_costs()})


def vendor_row(v) -> dict:
    return {"id": str(v.pk), "name": v.name, "is_individual": v.is_individual,
            "default_subcategory": v.default_subcategory.code if v.default_subcategory_id else "", "notes": v.notes}


class VendorListCreateView(APIView):
    def get_permissions(self):
        cap = Capability.RECORD_EXPENSE if self.request.method == "POST" else Capability.VIEW_TRANSACTIONS
        return [require_capability(cap, FINANCE)()]

    def get(self, request):
        vendors = Vendor.objects.filter(is_active=True).select_related("default_subcategory")
        return Response({"results": [vendor_row(v) for v in vendors]})

    def post(self, request):
        data = VendorInputSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        vendor = ExpenseService(request.user).create_vendor(**data.validated_data)
        return Response(vendor_row(vendor), status=201)
