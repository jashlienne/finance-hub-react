from decimal import Decimal

from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.expenses.domain import ExpenseFact, expense_summary
from apps.finance.expenses.enums import ExpenseCategory
from apps.finance.expenses.models import Expense
from apps.finance.expenses.repositories import ExpenseRepository
from apps.finance.expenses.services import ExpenseService
from apps.finance.hub.access import Capability
from apps.platform.core.api.permissions import require_capability
from apps.platform.core.enums import Module

FINANCE = Module.FINANCE


def expense_row(e) -> dict:
    return {
        "id": str(e.pk), "expense_date": e.expense_date.isoformat(), "category": e.category, "title": e.title,
        "amount": e.amount, "payment_method": e.payment_method, "is_recurring": e.is_recurring, "status": e.status,
    }


class ExpenseInputSerializer(serializers.Serializer):
    expense_date = serializers.DateField()
    category = serializers.ChoiceField(choices=[c.value for c in ExpenseCategory])
    title = serializers.CharField(max_length=200)
    amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.01"))
    payment_method = serializers.CharField(max_length=60, required=False)
    is_recurring = serializers.BooleanField(required=False)


class ExpenseListCreateView(APIView):
    def get_permissions(self):
        cap = Capability.RECORD_EXPENSE if self.request.method == "POST" else Capability.VIEW_TRANSACTIONS
        return [require_capability(cap, FINANCE)()]

    def get(self, request):
        approved = ExpenseRepository().approved()
        facts = [ExpenseFact(e.category, e.amount, e.is_recurring) for e in approved]
        return Response({"summary": expense_summary(facts), "results": [expense_row(e) for e in Expense.objects.all()[:500]]})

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
